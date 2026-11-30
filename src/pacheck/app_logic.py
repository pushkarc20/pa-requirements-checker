"""Logic behind the local demo app (Step 8, D-009), kept free of Streamlit so it is testable.

- Only the bundled synthetic cases can be checked; the app has no file upload.
- The coordinator note is the template note by default (EVAL_RESULTS, wording run 1).
- The experimental AI note goes through generate_note, so nothing is sent unless the user
  approved the exact payload shown (its SHA-256), and a failed reply falls back to the template.
"""

import json
import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from pacheck.engine import EvaluationResult, evaluate
from pacheck.llm.base import LLMClient
from pacheck.outputs import gap_report, questionnaire_response
from pacheck.parse import load_bundle
from pacheck.payload import NotePayload, Wording, build_payload, payload_json, payload_sha256
from pacheck.rules import Policy
from pacheck.summary import STATUS_LABELS, Note, NoteResult, generate_note, template_note

ROOT = Path(__file__).resolve().parents[2]
FIXTURES_DIR = ROOT / "fixtures" / "patients"
FOLDERS = ("dev", "heldout")
AI_MODELS = ("claude-haiku-5-5", "claude-sonnet-5-5")
AI_STATUS = (
    "Not chosen in evaluation: in wording run 1 both models wrote notes with wrong counts "
    "or added facts (docs/EVAL_RESULTS.md), so the template note is the default."
)


@dataclass(frozen=True)
class Case:
    case_id: str
    folder: str
    as_of: date
    purpose: str
    bundle_path: Path

    @property
    def label(self) -> str:
        return f"{self.case_id} ({self.folder}): {self.purpose}"


@dataclass(frozen=True)
class CheckResult:
    case: Case
    result: EvaluationResult
    questionnaire_response: dict
    gap_report: dict
    payload: NotePayload
    template: Note


def list_cases(fixtures_dir: Path = FIXTURES_DIR) -> list[Case]:
    """The bundled synthetic cases, dev first, then held-out, each sorted by ID."""
    cases = []
    for folder in FOLDERS:
        for expected_path in sorted((fixtures_dir / folder).glob("*.expected.json")):
            expected = json.loads(expected_path.read_text(encoding="utf-8"))
            case_id = expected["case_id"]
            cases.append(
                Case(
                    case_id=case_id,
                    folder=folder,
                    as_of=date.fromisoformat(expected["as_of"]),
                    purpose=expected["purpose"],
                    bundle_path=expected_path.with_name(f"{case_id}.bundle.json"),
                )
            )
    return cases


def run_check(case: Case, as_of: date, policy: Policy, wording: Wording) -> CheckResult:
    """Evaluate one case on one as-of date and build every output the app shows."""
    result = evaluate(load_bundle(case.bundle_path), policy, as_of)
    report = gap_report(result, policy)
    payload = build_payload(report, policy, wording)
    return CheckResult(
        case=case,
        result=result,
        questionnaire_response=questionnaire_response(result, policy),
        gap_report=report,
        payload=payload,
        template=template_note(payload, wording),
    )


def status_rows(check: CheckResult, wording: Wording) -> list[dict]:
    """One table row per item, in questionnaire order."""
    return [
        {
            "Item": item["link_id"],
            "Requirement": wording.requirements[item["link_id"]],
            "Status": STATUS_LABELS[item["status"]],
            "Reason": item["reason"],
            "Explanation": wording.reasons[item["reason"]],
            "Evidence": ", ".join(item["evidence"]),
        }
        for item in check.gap_report["items"]
    ]


def status_counts(check: CheckResult) -> dict[str, int]:
    """Counts per status label, in the gap report's order, leaving out zero counts."""
    return {STATUS_LABELS[s]: n for s, n in check.gap_report["summary"].items() if n}


def payload_preview(check: CheckResult) -> tuple[str, str]:
    """The exact text that would be sent, and its SHA-256, for the user to approve."""
    return payload_json(check.payload), payload_sha256(check.payload)


def api_key_present() -> bool:
    """Only checks that the variable is set; the key itself is never read here."""
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def ai_note(
    check: CheckResult, wording: Wording, client: LLMClient | None, approved_sha256: str | None
) -> NoteResult:
    """The experimental AI note; generate_note enforces the approval gate and fallback."""
    return generate_note(check.payload, wording, client=client, approved_sha256=approved_sha256)
