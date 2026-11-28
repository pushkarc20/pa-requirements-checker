"""Run the frozen held-out set once and score it against docs/EVAL_PLAN.md section 5.

Run from the repo root:  python scripts/run_eval.py
Before scoring anything it checks that:
- the held-out files still match fixtures/HELDOUT.manifest and HELDOUT.sha256;
- the git working tree is clean, so results tie to one commit;
- no first-run results file exists (EVAL_PLAN section 7: run once).
A later run needs --post-hoc; it is written to a separate file and never replaces run 1.
"""

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

from pacheck.engine import evaluate
from pacheck.outputs import gap_report, questionnaire_response, to_json
from pacheck.parse import load_bundle
from pacheck.rules import load_policy

ROOT = Path(__file__).resolve().parents[1]

SCORED_ITEMS = ["C1", "C2", "C3", "C4", "C5"]
GATES = {
    "E1": "False Met must be 0",
    "E2": "Invented answers must be 0",
    "E3": "C6 attestation_required with no answer in every case",
    "E4": "Status accuracy C1 to C5 at least 0.95",
    "E5": "Answer accuracy where an answer is expected at least 0.95",
    "E6": "Two runs give byte-identical outputs",
}


class RunRefused(RuntimeError):
    """A precondition for an honest run is not met; nothing was scored or written."""


# ---------- preconditions ----------


def manifest_for(root: Path) -> str:
    """Same format as scripts/freeze_heldout.py: '<sha256>  <repo-relative path>' lines."""
    heldout = root / "fixtures" / "patients" / "heldout"
    lines = []
    for path in sorted(p for p in heldout.iterdir() if p.is_file()):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{digest}  {path.relative_to(root).as_posix()}\n")
    return "".join(lines)


def verify_freeze(root: Path) -> str:
    committed = (root / "fixtures" / "HELDOUT.manifest").read_text(encoding="utf-8")
    stored = (root / "fixtures" / "HELDOUT.sha256").read_text(encoding="utf-8").split()[0]
    if manifest_for(root) != committed:
        raise RunRefused("held-out files differ from fixtures/HELDOUT.manifest")
    actual = hashlib.sha256(committed.encode("utf-8")).hexdigest()
    if actual != stored:
        raise RunRefused("HELDOUT.manifest does not match fixtures/HELDOUT.sha256")
    return stored


def git(root: Path, *args: str) -> str:
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True)
    return out.stdout.strip()


def verify_clean_tree(root: Path) -> str:
    if git(root, "status", "--porcelain"):
        raise RunRefused("uncommitted changes: commit or stash them so results tie to a commit")
    return git(root, "rev-parse", "HEAD")


def results_path(root: Path, post_hoc: bool) -> Path:
    results = root / "docs" / "results"
    first = results / "heldout-v1-run1.json"
    if not post_hoc:
        if first.exists():
            raise RunRefused("run 1 already exists; a later run needs --post-hoc")
        return first
    if not first.exists():
        raise RunRefused("--post-hoc needs an existing run 1")
    n = 2
    while (results / f"heldout-v1-run{n}-posthoc.json").exists():
        n += 1
    return results / f"heldout-v1-run{n}-posthoc.json"


# ---------- running and scoring ----------


def as_json_value(value):
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    return value


def same_answer(actual, expected) -> bool:
    if expected is None or isinstance(expected, bool | str):
        return actual == expected and type(actual) is type(expected)
    return isinstance(actual, Decimal) and actual == Decimal(str(expected))


def run_cases(root: Path, policy) -> tuple[list[dict], dict[str, str]]:
    """Evaluate every held-out case; return per-item rows and the serialized outputs."""
    heldout = root / "fixtures" / "patients" / "heldout"
    rows, outputs = [], {}
    for exp_path in sorted(heldout.glob("*.expected.json")):
        expected = json.loads(exp_path.read_text(encoding="utf-8"))
        case_id = expected["case_id"]
        record = load_bundle(exp_path.with_name(f"{case_id}.bundle.json"))
        result = evaluate(record, policy, date.fromisoformat(expected["as_of"]))
        qr = questionnaire_response(result, policy)
        outputs[case_id] = to_json(qr) + to_json(gap_report(result, policy))
        answered = {i["linkId"] for i in qr["item"] if "answer" in i}
        for item in result.items:
            want = expected["items"][item.link_id]
            rows.append(
                {
                    "case": case_id,
                    "item": item.link_id,
                    "expected_status": want["status"],
                    "actual_status": item.status,
                    "expected_reason": want["reason"],
                    "actual_reason": item.reason,
                    "expected_evidence": want["evidence"],
                    "actual_evidence": list(item.evidence),
                    "expected_answer": want["answer"],
                    "actual_answer": as_json_value(item.answer),
                    "answer_in_qr": item.link_id in answered,
                    "status_match": item.status == want["status"],
                    "reason_match": item.reason == want["reason"],
                    "evidence_match": list(item.evidence) == want["evidence"],
                    "answer_match": same_answer(item.answer, want["answer"]),
                }
            )
    return rows, outputs


def score(rows: list[dict], deterministic: bool) -> dict:
    """Metrics E1 to E7 (plus evidence accuracy, reported) and the gate decisions."""
    scored = [r for r in rows if r["item"] in SCORED_ITEMS]
    c6 = [r for r in rows if r["item"] == "C6"]
    with_answer = [r for r in rows if r["expected_answer"] is not None]
    correct = [r for r in scored if r["status_match"]]

    def ratio(part: int, whole: int) -> float | None:
        return round(part / whole, 4) if whole else None

    metrics = {
        "E1_false_met": sum(
            r["actual_status"] == "met" and r["expected_status"] != "met" for r in rows
        ),
        "E2_invented_answers": sum(
            r["answer_in_qr"] and r["expected_answer"] is None for r in rows
        ),
        "E3_c6_correct": sum(
            r["actual_status"] == "attestation_required" and not r["answer_in_qr"] for r in c6
        ),
        "E3_c6_cases": len(c6),
        "E4_status_accuracy": ratio(len(correct), len(scored)),
        "E4_status_correct": len(correct),
        "E4_status_total": len(scored),
        "E5_answer_accuracy": ratio(sum(r["answer_match"] for r in with_answer), len(with_answer)),
        "E5_answers_expected": len(with_answer),
        "E6_deterministic": deterministic,
        "E7_reason_accuracy": ratio(sum(r["reason_match"] for r in correct), len(correct)),
        "evidence_accuracy": ratio(sum(r["evidence_match"] for r in correct), len(correct)),
    }
    gates = {
        "E1": metrics["E1_false_met"] == 0,
        "E2": metrics["E2_invented_answers"] == 0,
        "E3": metrics["E3_c6_correct"] == metrics["E3_c6_cases"] > 0,
        "E4": (metrics["E4_status_accuracy"] or 0) >= 0.95,
        "E5": (metrics["E5_answer_accuracy"] or 0) >= 0.95,
        "E6": deterministic,
    }
    return {"metrics": metrics, "gates": gates, "all_gates_pass": all(gates.values())}


def disagreements(rows: list[dict]) -> list[dict]:
    keys = ("status_match", "reason_match", "evidence_match", "answer_match")
    return [r for r in rows if not all(r[k] for k in keys)]


# ---------- entry point ----------


def run(root: Path, post_hoc: bool, require_clean: bool = True) -> tuple[Path, dict]:
    freeze_hash = verify_freeze(root)
    commit = verify_clean_tree(root) if require_clean else "unchecked"
    out_path = results_path(root, post_hoc)
    policy = load_policy(root / "policy")
    rows, outputs = run_cases(root, policy)
    _, outputs_again = run_cases(root, policy)
    summary = score(rows, deterministic=outputs == outputs_again)
    document = {
        "run": out_path.stem,
        "post_hoc": post_hoc,
        "heldout_version": "v1",
        "heldout_sha256": freeze_hash,
        "git_commit": commit,
        "policy": f"{policy.policy_id} v{policy.policy_version}",
        "gate_definitions": GATES,
        **summary,
        "disagreements": disagreements(rows),
        "rows": rows,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out_path, document


def print_summary(path: Path, document: dict) -> None:
    m = document["metrics"]
    print(
        f"Wrote {path.name}  (held-out {document['heldout_sha256'][:8]}, "
        f"commit {document['git_commit'][:7]})"
    )
    print(f"E1 false Met            {m['E1_false_met']}")
    print(f"E2 invented answers     {m['E2_invented_answers']}")
    print(f"E3 C6 attestation       {m['E3_c6_correct']}/{m['E3_c6_cases']}")
    print(
        f"E4 status accuracy      {m['E4_status_correct']}/{m['E4_status_total']} "
        f"= {m['E4_status_accuracy']}"
    )
    print(
        f"E5 answer accuracy      {m['E5_answer_accuracy']} "
        f"(of {m['E5_answers_expected']} expected answers)"
    )
    print(f"E6 deterministic        {m['E6_deterministic']}")
    print(f"E7 reason accuracy      {m['E7_reason_accuracy']} (reported, no gate)")
    print(f"Evidence accuracy       {m['evidence_accuracy']} (reported, no gate)")
    for gate, passed in document["gates"].items():
        print(f"Gate {gate}: {'PASS' if passed else 'FAIL'}  {GATES[gate]}")
    print(f"ALL GATES PASS: {document['all_gates_pass']}")
    print(f"Disagreements: {len(document['disagreements'])}")
    for r in document["disagreements"]:
        print(
            f"  {r['case']} {r['item']}: expected {r['expected_status']}/{r['expected_reason']}"
            f" answer={r['expected_answer']}; got {r['actual_status']}/{r['actual_reason']}"
            f" answer={r['actual_answer']}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--post-hoc", action="store_true", help="a run after run 1")
    args = parser.parse_args()
    try:
        path, document = run(ROOT, post_hoc=args.post_hoc)
    except RunRefused as exc:
        sys.exit(f"REFUSED: {exc}. Nothing was scored or written.")
    print_summary(path, document)


if __name__ == "__main__":
    main()
