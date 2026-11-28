"""Outputs built from an EvaluationResult: QuestionnaireResponse and gap report.

Both are plain JSON-ready dicts with a fixed key order, so the same inputs always
serialize to byte-identical JSON (docs/SPEC.md sections 5, 7 and 8).
"""

import json
from decimal import Decimal

from pacheck.engine import ATTESTATION, MET, MISSING, NEEDS_REVIEW, NOT_MET, EvaluationResult
from pacheck.parse import SYNTHETIC_TAG
from pacheck.rules import Policy

INFORMATION_ORIGIN = "http://hl7.org/fhir/us/davinci-dtr/StructureDefinition/information-origin"
STATUS_ORDER = [MET, NOT_MET, MISSING, NEEDS_REVIEW, ATTESTATION]


def _json_number(value: Decimal) -> int | float:
    return int(value) if value == value.to_integral_value() else float(value)


def _answer(value: bool | Decimal | str, answer_type: str) -> dict:
    if answer_type == "boolean":
        answer = {"valueBoolean": value}
    elif answer_type == "decimal":
        answer = {"valueDecimal": _json_number(value)}
    else:
        answer = {"valueDate": value}
    # DTR information-origin: auto-populated by the client; no author (invariant dtrx-1)
    answer["extension"] = [
        {"url": INFORMATION_ORIGIN, "extension": [{"url": "source", "valueCode": "auto-client"}]}
    ]
    return answer


def questionnaire_response(result: EvaluationResult, policy: Policy) -> dict:
    """In-progress QuestionnaireResponse; answers only where the engine derived one."""
    items = []
    for item in result.items:
        entry: dict = {"linkId": item.link_id, "text": policy.item_text[item.link_id]}
        if item.answer is not None and item.status in (MET, NOT_MET):
            entry["answer"] = [_answer(item.answer, policy.items[item.link_id]["answer_type"])]
        items.append(entry)
    return {
        "resourceType": "QuestionnaireResponse",
        "meta": {"tag": [dict(SYNTHETIC_TAG)]},
        "questionnaire": f"{result.questionnaire_url}|{result.questionnaire_version}",
        "status": "in-progress",
        "item": items,
    }


def gap_report(result: EvaluationResult, policy: Policy) -> dict:
    """Per-item facts for the coordinator and the wording layer (no patient record)."""
    counts = {status: 0 for status in STATUS_ORDER}
    items = []
    for item in result.items:
        counts[item.status] += 1
        answer = item.answer
        if isinstance(answer, Decimal):
            answer = _json_number(answer)
        items.append(
            {
                "link_id": item.link_id,
                "criterion": item.link_id,
                "text": policy.item_text[item.link_id],
                "status": item.status,
                "reason": item.reason,
                "evidence": list(item.evidence),
                "answer": answer,
            }
        )
    return {
        "as_of": result.as_of.isoformat(),
        "policy": f"{result.policy_id} v{result.policy_version}",
        "questionnaire": f"{result.questionnaire_url}|{result.questionnaire_version}",
        "summary": counts,
        "items": items,
    }


def to_json(document: dict) -> str:
    """Canonical serialization: fixed key order, two-space indent, final newline."""
    return json.dumps(document, indent=2, ensure_ascii=False) + "\n"
