"""Replay validator v2 on the saved run-1 notes (EVAL_PLAN section 10, D-011). No model calls.

Run from the repo root:
  python scripts/replay_validator.py
Reads docs/results/wording-run1.json, wording-review.md (the committed hand verdicts) and
wording-payloads.json, checks every note that passed the run-1 validator with the current
validator, and writes docs/results/validator-v2-replay1.json. Refuses to overwrite it.
The replay is not independent evidence: v2 was designed with these notes in view.
"""

import json
import re
import sys
from pathlib import Path

from pacheck.payload import NotePayload, load_wording
from pacheck.summary import VALIDATOR_VERSION, Note, template_note, validate_note

ROOT = Path(__file__).resolve().parents[1]
HAIKU, SONNET = "claude-haiku-5-5", "claude-sonnet-5-5"
# Pre-registered in EVAL_PLAN section 10 (V1 and V4): (model, case) of run-1 hand-review failures.
COUNT_FAILURES = {
    (HAIKU, "H02"),
    (HAIKU, "D19"),
    (HAIKU, "D09"),
    (HAIKU, "D05"),
    (HAIKU, "D04"),
    (HAIKU, "D12"),
    (HAIKU, "H07"),
    (HAIKU, "D07"),
    (SONNET, "D09"),
    (SONNET, "H08"),
}
ADDED_FACT_FAILURES = {(HAIKU, "D18"), (SONNET, "D18")}
HEADER = re.compile(r"^## (\S+) · payload ([0-9a-f]{8}) ·", re.MULTILINE)
VERDICT = re.compile(r"^Verdict:\s*(PASS|FAIL)\b", re.MULTILINE)
OUTPUT = "validator-v2-replay1.json"


class Refused(RuntimeError):
    """A precondition is not met; nothing was written."""


def hand_verdicts(review_text: str) -> dict[tuple[str, str], str]:
    """(model, payload SHA-256 prefix) -> PASS or FAIL, from the committed review sheet."""
    headers, verdicts = HEADER.findall(review_text), VERDICT.findall(review_text)
    if len(headers) != len(verdicts):
        raise Refused("every note block in the review sheet needs a PASS or FAIL verdict")
    return dict(zip(headers, verdicts, strict=True))


def replay(
    run_doc: dict,
    review_text: str,
    payloads_doc: dict,
    count_failures: set = COUNT_FAILURES,
    added_fact_failures: set = ADDED_FACT_FAILURES,
) -> dict:
    """Check every run-1 note that passed the old validator; score V1 to V4."""
    payloads = {
        e["sha256"]: NotePayload.model_validate_json(json.dumps(e["payload"]))
        for e in payloads_doc["payloads"]
    }
    verdicts = hand_verdicts(review_text)
    rows = []
    for record in run_doc["records"]:
        if not record["passed_validator"]:
            continue
        payload = payloads[record["payload_sha256"]]
        note = Note.model_validate_json(json.dumps(record["note"]))
        problems = validate_note(note, payload)
        rows.append(
            {
                "model": record["model"],
                "cases": record["cases"],
                "payload_sha256_prefix": record["payload_sha256"][:8],
                "hand_review": verdicts[(record["model"], record["payload_sha256"][:8])],
                "v2_rejects": bool(problems),
                "v2_problems": problems,
            }
        )

    def in_set(row: dict, keys: set) -> bool:
        return any((row["model"], case) in keys for case in row["cases"])

    count_rows = [r for r in rows if in_set(r, count_failures)]
    found = {(r["model"], c) for r in count_rows for c in r["cases"]} & count_failures
    if found != count_failures:
        raise Refused(f"pre-registered count failures not found: {sorted(count_failures - found)}")
    passed_rows = [r for r in rows if r["hand_review"] == "PASS"]
    added_rows = [r for r in rows if in_set(r, added_fact_failures)]
    wording = load_wording(ROOT / "policy")
    template_ok = sum(
        validate_note(template_note(payload, wording), payload) == []
        for payload in payloads.values()
    )
    metrics = {
        "V1_count_failures_rejected": [sum(r["v2_rejects"] for r in count_rows), len(count_rows)],
        "V2_hand_passed_rejected": [sum(r["v2_rejects"] for r in passed_rows), len(passed_rows)],
        "V3_template_passes": [template_ok, len(payloads)],
        "V4_added_fact_rejected": [sum(r["v2_rejects"] for r in added_rows), len(added_rows)],
    }
    gates = {
        "V1": metrics["V1_count_failures_rejected"][0] == len(count_rows),
        "V2": metrics["V2_hand_passed_rejected"][0] == 0,
        "V3": template_ok == len(payloads),
    }
    return {
        "replay": "validator-v2-replay1",
        "validator": VALIDATOR_VERSION,
        "of_run": run_doc["run"],
        "note": "Not independent evidence: v2 was designed with these notes in view (D-011).",
        "metrics": metrics,
        "gates": gates,
        "all_gates_passed": all(gates.values()),
        "rows": rows,
    }


def main() -> None:
    results = ROOT / "docs" / "results"
    out = results / OUTPUT
    try:
        if out.exists():
            raise Refused(f"{OUTPUT} already exists")
        run_doc = json.loads((results / "wording-run1.json").read_text(encoding="utf-8"))
        payload_text = (results / "wording-payloads.json").read_text(encoding="utf-8")
        review_text = (results / "wording-review.md").read_text(encoding="utf-8")
        document = replay(run_doc, review_text, json.loads(payload_text))
    except Refused as exc:
        sys.exit(f"REFUSED: {exc}. Nothing was written.")
    out.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in document.items() if k != "rows"}, indent=2))
    print(f"Saved to docs/results/{OUTPUT}")


if __name__ == "__main__":
    main()
