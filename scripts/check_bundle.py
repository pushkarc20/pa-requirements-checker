"""Check one synthetic FHIR Bundle from any source, outside the demo app.

The Streamlit app only checks the bundled fixtures (D-009). This script is the
integration entry point for other tools, such as the care-journey portfolio,
that hold their own synthetic record. Same parser, engine, policy and template
note as the app; no model is called.

Usage:
    python scripts/check_bundle.py RECORD.json --as-of 2026-08-01          # readable summary
    python scripts/check_bundle.py RECORD.json --as-of 2026-08-01 --json   # machine-readable
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from pacheck.engine import evaluate
from pacheck.outputs import gap_report, questionnaire_response
from pacheck.parse import BundleRejected, load_bundle
from pacheck.payload import build_payload, load_wording
from pacheck.rules import load_policy
from pacheck.summary import STATUS_LABELS, template_note


def check(path: Path, as_of: date) -> dict:
    policy, wording = load_policy(), load_wording()
    result = evaluate(load_bundle(path), policy, as_of)
    report = gap_report(result, policy)
    note = template_note(build_payload(report, policy, wording), wording)
    return {
        "gap_report": report,
        "questionnaire_response": questionnaire_response(result, policy),
        "note": note.model_dump(mode="json"),
        "explanations": {i["link_id"]: wording.reasons[i["reason"]] for i in report["items"]},
        "requirements": {i["link_id"]: wording.requirements[i["link_id"]] for i in report["items"]},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("bundle", type=Path, help="synthetic FHIR R4 Bundle (type collection)")
    parser.add_argument(
        "--as-of", required=True, type=date.fromisoformat, help="date of the request"
    )
    parser.add_argument("--json", action="store_true", help="print JSON instead of a summary")
    args = parser.parse_args()
    try:
        out = check(args.bundle, args.as_of)
    except BundleRejected as exc:
        print(f"Bundle rejected: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    report = out["gap_report"]
    print(f"{report['policy']}, as of {report['as_of']}")
    print(out["note"]["headline"])
    for item in report["items"]:
        print(
            f"  {item['link_id']}  {STATUS_LABELS[item['status']]:<22} "
            f"{out['requirements'][item['link_id']]}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
