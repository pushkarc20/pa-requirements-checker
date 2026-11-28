"""Step 7 wording comparison: claude-sonnet-5-5 vs claude-haiku-5-5 (EVAL_PLAN section 8).

Three commands, run from the repo root:
  python scripts/compare_models.py prepare
      Builds every unique payload from the dev and held-out gap reports and writes
      docs/results/wording-payloads.json. Prints its SHA-256. Review and commit it.
  python scripts/compare_models.py run --approve <sha256>
      Sends exactly those payloads (and nothing else) to both models, only if the
      SHA-256 matches and the git tree is clean. Writes wording-run1.json and the
      hand-review sheet wording-review.md. Refuses to run twice.
  python scripts/compare_models.py decide
      Reads your PASS/FAIL verdicts from wording-review.md and applies the fixed
      model-choice rule. Writes wording-decision.json.
The API key is read by the SDK from the ANTHROPIC_API_KEY environment variable.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

from pacheck.engine import evaluate
from pacheck.llm.anthropic_client import AnthropicClient
from pacheck.outputs import gap_report
from pacheck.parse import load_bundle
from pacheck.payload import NotePayload, build_payload, load_wording, payload_json, payload_sha256
from pacheck.rules import load_policy
from pacheck.summary import Note, generate_note, render_note, template_note, validate_note

ROOT = Path(__file__).resolve().parents[1]
CHEAP, STRONG = "claude-haiku-5-5", "claude-sonnet-5-5"
MODELS = [CHEAP, STRONG]
PRICE_PER_MTOK = {STRONG: (2.00, 10.00), CHEAP: (0.10, 0.50)}  # input, output (D-005)
VERDICT = re.compile(r"^Verdict:\s*(PASS|FAIL|\?)\s*(.*)$", re.MULTILINE)


class Refused(RuntimeError):
    """A precondition is not met; nothing was sent or written."""


def results_dir(root: Path) -> Path:
    return root / "docs" / "results"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# ---------- prepare ----------


def collect_payloads(root: Path) -> list[dict]:
    """One entry per unique payload, with the cases that produce it (dev, then held-out)."""
    policy, wording = load_policy(root / "policy"), load_wording(root / "policy")
    entries: dict[str, dict] = {}
    for folder in ("dev", "heldout"):
        for exp_path in sorted((root / "fixtures" / "patients" / folder).glob("*.expected.json")):
            expected = json.loads(exp_path.read_text(encoding="utf-8"))
            case_id = expected["case_id"]
            record = load_bundle(exp_path.with_name(f"{case_id}.bundle.json"))
            result = evaluate(record, policy, date.fromisoformat(expected["as_of"]))
            payload = build_payload(gap_report(result, policy), policy, wording)
            sha = payload_sha256(payload)
            entry = entries.setdefault(
                sha, {"sha256": sha, "cases": [], "payload": json.loads(payload_json(payload))}
            )
            entry["cases"].append(case_id)
    return list(entries.values())


def payloads_text(entries: list[dict]) -> str:
    return json.dumps({"payloads": entries}, indent=2, ensure_ascii=False) + "\n"


def prepare(root: Path) -> tuple[Path, str, int]:
    path = results_dir(root) / "wording-payloads.json"
    if path.exists():
        raise Refused(f"{path.name} already exists")
    entries = collect_payloads(root)
    text = payloads_text(entries)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path, sha256_text(text), len(entries)


# ---------- run ----------


def git_clean_commit(root: Path) -> str:
    def git(*args: str) -> str:
        out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True)
        return out.stdout.strip()

    if git("status", "--porcelain"):
        raise Refused("uncommitted changes: commit the payload file first")
    return git("rev-parse", "HEAD")


def cost_usd(model: str, input_tokens: int | None, output_tokens: int | None) -> float:
    price_in, price_out = PRICE_PER_MTOK[model]
    return ((input_tokens or 0) * price_in + (output_tokens or 0) * price_out) / 1_000_000


def run(root: Path, approve: str, clients: dict | None = None, require_clean: bool = True):
    path = results_dir(root) / "wording-payloads.json"
    run_path = results_dir(root) / "wording-run1.json"
    if not path.exists():
        raise Refused("run 'prepare' first")
    text = path.read_text(encoding="utf-8")
    if sha256_text(text) != approve:
        raise Refused("the approved SHA-256 does not match wording-payloads.json")
    if payloads_text(collect_payloads(root)) != text:
        raise Refused("payloads built now differ from the approved file")
    if run_path.exists():
        raise Refused("wording-run1.json already exists")
    commit = git_clean_commit(root) if require_clean else "unchecked"

    wording = load_wording(root / "policy")
    entries = json.loads(text)["payloads"]
    payloads = [NotePayload.model_validate_json(json.dumps(e["payload"])) for e in entries]
    records = []
    for model in MODELS:
        client = (clients or {}).get(model) or AnthropicClient.for_model(model)
        for entry, payload in zip(entries, payloads, strict=True):
            started = time.monotonic()
            result = generate_note(payload, wording, client, approved_sha256=entry["sha256"])
            seconds = round(time.monotonic() - started, 2)
            replied = result.source == "model" or result.fallback_reason == (
                "model note failed validation"
            )
            records.append(
                {
                    "model": model,
                    "payload_sha256": entry["sha256"],
                    "cases": entry["cases"],
                    "source": result.source,
                    "replied": replied,
                    "passed_validator": result.source == "model",
                    "fallback_reason": result.fallback_reason,
                    "problems": list(result.problems),
                    "note": result.note.model_dump(mode="json"),
                    "fallback_note_valid": result.source == "model"
                    or validate_note(template_note(payload, wording), payload) == [],
                    "input_tokens": result.input_tokens,
                    "output_tokens": result.output_tokens,
                    "cost_usd": cost_usd(model, result.input_tokens, result.output_tokens),
                    "seconds": seconds,
                }
            )
    document = {
        "run": "wording-run1",
        "git_commit": commit,
        "payloads_sha256": approve,
        "models": MODELS,
        "summary": summarize(records),
        "records": records,
    }
    run_path.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    review_path = results_dir(root) / "wording-review.md"
    review_path.write_text(review_sheet(records, entries), encoding="utf-8")
    return run_path, review_path, document


def summarize(records: list[dict]) -> dict:
    out = {}
    for model in MODELS:
        mine = [r for r in records if r["model"] == model]
        replied = [r for r in mine if r["replied"]]
        passed = [r for r in mine if r["passed_validator"]]
        out[model] = {
            "payloads": len(mine),
            "replies": len(replied),
            "api_failures": len(mine) - len(replied),
            "W1_validator_pass_rate": round(len(passed) / len(replied), 4) if replied else None,
            "W3_fallback_correct": all(r["fallback_note_valid"] for r in mine),
            "W4_total_cost_usd": round(sum(r["cost_usd"] for r in mine), 6),
            "W4_mean_seconds": round(sum(r["seconds"] for r in mine) / len(mine), 2)
            if mine
            else None,
        }
    return out


def review_sheet(records: list[dict], entries: list[dict]) -> str:
    """One block per model note that passed the validator; you fill in each verdict."""
    by_sha = {e["sha256"]: e for e in entries}
    lines = [
        "# Wording hand review (EVAL_PLAN W2)",
        "",
        "For each note, replace `?` after `Verdict:` with PASS or FAIL (add a reason after",
        "FAIL). FAIL if the note gets any item, status or fact wrong, adds anything not in",
        "the payload, or suggests approval or clinical advice. Review every claude-haiku-5-5",
        "note first; claude-sonnet-5-5 notes are needed only if Haiku does not qualify (D-007).",
        "",
    ]
    for r in sorted(records, key=lambda r: (r["model"] != CHEAP, r["payload_sha256"])):
        if not r["passed_validator"]:
            continue
        payload = by_sha[r["payload_sha256"]]["payload"]
        lines.append(
            f"## {r['model']} · payload {r['payload_sha256'][:8]} · {', '.join(r['cases'])}"
        )
        lines.append("")
        lines.append("Payload items needing attention:")
        for item in payload["items"]:
            if item["status"] != "met":
                lines.append(f"- {item['link_id']} {item['status']}: {item['explanation']}")
        lines.append("")
        lines.append("Note:")
        lines.append("")
        note_text = render_note(Note.model_validate_json(json.dumps(r["note"])))
        lines.extend(f"> {line}" if line else ">" for line in note_text.rstrip("\n").split("\n"))
        lines.append("")
        lines.append("Verdict: ?")
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


# ---------- decide ----------


def read_verdicts(review_text: str) -> dict[str, list[str]]:
    """Verdicts in sheet order, grouped by model (Haiku first, as in the sheet)."""
    headers = re.findall(r"^## (\S+) · payload", review_text, flags=re.MULTILINE)
    verdicts = VERDICT.findall(review_text)
    if len(headers) != len(verdicts):
        raise Refused("every note block needs exactly one Verdict line")
    grouped: dict[str, list[str]] = {model: [] for model in MODELS}
    for model, (verdict, _) in zip(headers, verdicts, strict=True):
        grouped[model].append(verdict)
    return grouped


def choose_model(summary: dict, verdicts: dict[str, list[str]]) -> dict:
    """The fixed rule from EVAL_PLAN section 8."""

    def reviewed(model: str) -> bool:
        return bool(verdicts[model]) and "?" not in verdicts[model]

    def w2_failures(model: str) -> int:
        return verdicts[model].count("FAIL")

    w1 = {m: summary[m]["W1_validator_pass_rate"] or 0.0 for m in MODELS}
    if not reviewed(CHEAP):
        raise Refused(f"review every {CHEAP} note first (no '?' left)")
    gap_points = round((w1[STRONG] - w1[CHEAP]) * 100, 6)  # avoid float edge effects
    if w2_failures(CHEAP) == 0 and w1[CHEAP] >= 0.90 and gap_points <= 5:
        return {"choice": CHEAP, "reason": "Haiku: W2 = 0, W1 >= 0.90, within 5 points of Sonnet"}
    if not reviewed(STRONG):
        raise Refused(f"{CHEAP} does not qualify: review every {STRONG} note too")
    if w2_failures(STRONG) == 0 and w1[STRONG] >= 0.90:
        return {"choice": STRONG, "reason": "Haiku did not qualify; Sonnet: W2 = 0, W1 >= 0.90"}
    return {"choice": "template-only", "reason": "neither model met the rule"}


def decide(root: Path) -> tuple[Path, dict]:
    run_doc = json.loads((results_dir(root) / "wording-run1.json").read_text(encoding="utf-8"))
    review = (results_dir(root) / "wording-review.md").read_text(encoding="utf-8")
    verdicts = read_verdicts(review)
    decision = choose_model(run_doc["summary"], verdicts)
    document = {
        "run": run_doc["run"],
        "W1_validator_pass_rate": {
            m: run_doc["summary"][m]["W1_validator_pass_rate"] for m in MODELS
        },
        "W2_hand_review": {
            m: {
                "reviewed": len(verdicts[m]) - verdicts[m].count("?"),
                "fail": verdicts[m].count("FAIL"),
            }
            for m in MODELS
        },
        **decision,
    }
    path = results_dir(root) / "wording-decision.json"
    path.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    return path, document


# ---------- entry point ----------


def main() -> None:
    parser = argparse.ArgumentParser(description="Step 7 wording comparison")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("prepare")
    run_cmd = sub.add_parser("run")
    run_cmd.add_argument("--approve", required=True, help="SHA-256 printed by 'prepare'")
    sub.add_parser("decide")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            path, sha, count = prepare(ROOT)
            print(f"Wrote {path.name}: {count} unique payloads. SHA-256: {sha}")
        elif args.command == "run":
            _, review_path, document = run(ROOT, args.approve)
            print(json.dumps(document["summary"], indent=2))
            print(f"Review sheet: {review_path.relative_to(ROOT)}")
        else:
            path, document = decide(ROOT)
            print(json.dumps(document, indent=2))
    except Refused as exc:
        sys.exit(f"REFUSED: {exc}. Nothing was sent or written.")


if __name__ == "__main__":
    main()
