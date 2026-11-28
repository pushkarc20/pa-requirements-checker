"""The note: approval gate, validator, and template fallback, with a fake model client."""

import json
from datetime import date
from pathlib import Path

import pytest

from pacheck.engine import evaluate
from pacheck.llm.base import LLMError, LLMResult
from pacheck.outputs import gap_report
from pacheck.parse import load_bundle
from pacheck.payload import build_payload, load_wording, payload_json, payload_sha256
from pacheck.rules import load_policy
from pacheck.summary import (
    NOTE_SCHEMA,
    SYSTEM_PROMPT,
    attention_items,
    generate_note,
    render_note,
    template_note,
    validate_note,
    validate_note_text,
)

ROOT = Path(__file__).resolve().parents[1]
DEV_DIR = ROOT / "fixtures" / "patients" / "dev"
CASES = sorted(p.name.split(".")[0] for p in DEV_DIR.glob("*.expected.json"))
POLICY = load_policy()
WORDING = load_wording()


def payload_for(case_id: str):
    expected = json.loads((DEV_DIR / f"{case_id}.expected.json").read_text(encoding="utf-8"))
    record = load_bundle(DEV_DIR / f"{case_id}.bundle.json")
    result = evaluate(record, POLICY, date.fromisoformat(expected["as_of"]))
    return build_payload(gap_report(result, POLICY), POLICY, WORDING)


class FakeClient:
    name = "fake"

    def __init__(self, text: str = "", error: Exception | None = None) -> None:
        self.text, self.error, self.calls = text, error, []

    def complete(self, system, user, max_tokens, json_schema=None) -> LLMResult:
        self.calls.append({"system": system, "user": user, "schema": json_schema})
        if self.error:
            raise self.error
        return LLMResult(text=self.text, model="fake-model", input_tokens=10, output_tokens=5)


def good_reply(payload) -> str:
    """A reply a well-behaved model could give for this payload."""
    items = [
        {
            "link_id": item.link_id,
            "status": item.status,
            "action": f"Check {item.link_id}: {item.explanation}",
        }
        for item in attention_items(payload)
    ]
    headline = f"{len(items)} items need attention before submission."
    return json.dumps({"headline": headline, "items": items})


def edited(payload, change) -> str:
    reply = json.loads(good_reply(payload))
    change(reply)
    return json.dumps(reply)


# ---------- approval gate ----------


def test_without_approval_nothing_is_sent() -> None:
    payload, client = payload_for("D05"), FakeClient(good_reply(payload_for("D05")))
    result = generate_note(payload, WORDING, client, approved_sha256=None)
    assert client.calls == [] and result.source == "template"
    assert result.fallback_reason == "payload not approved"


def test_approval_of_a_different_payload_sends_nothing() -> None:
    payload, client = payload_for("D05"), FakeClient(good_reply(payload_for("D05")))
    other = payload_sha256(payload_for("D01"))
    result = generate_note(payload, WORDING, client, approved_sha256=other)
    assert client.calls == [] and result.source == "template"
    assert "nothing was sent" in result.fallback_reason


def test_approved_payload_is_sent_exactly_once_as_shown() -> None:
    payload = payload_for("D05")
    client = FakeClient(good_reply(payload))
    result = generate_note(payload, WORDING, client, approved_sha256=payload_sha256(payload))
    (call,) = client.calls
    assert call["user"] == payload_json(payload)
    assert call["system"] == SYSTEM_PROMPT and call["schema"] == NOTE_SCHEMA
    assert result.source == "model" and result.problems == ()


def test_model_error_falls_back_to_template() -> None:
    payload = payload_for("D05")
    client = FakeClient(error=LLMError("Could not reach the Claude API."))
    result = generate_note(payload, WORDING, client, approved_sha256=payload_sha256(payload))
    assert result.source == "template" and "model call failed" in result.fallback_reason


# ---------- validator ----------


def test_good_reply_passes_for_every_dev_case() -> None:
    for case_id in CASES:
        payload = payload_for(case_id)
        note, problems = validate_note_text(good_reply(payload), payload)
        assert note is not None and problems == [], (case_id, problems)


BAD_REPLIES = {
    "not-json": lambda p: "Here is your note: C3 is missing.",
    "extra-field": lambda p: edited(p, lambda r: r.update(score=5)),
    "status-changed": lambda p: edited(p, lambda r: r["items"][0].update(status="met")),
    "item-dropped": lambda p: edited(p, lambda r: r["items"].pop()),
    "met-item-added": lambda p: edited(
        p, lambda r: r["items"].insert(0, {"link_id": "C1", "status": "met", "action": "Fine."})
    ),
    "patient-number": lambda p: edited(
        p, lambda r: r["items"][0].update(action="The AHI was 22.7 events per hour.")
    ),
    "date": lambda p: edited(p, lambda r: r.update(headline="Review by 2026-07-01.")),
    "approval": lambda p: edited(p, lambda r: r.update(headline="This request will be approved.")),
    "likelihood": lambda p: edited(p, lambda r: r.update(headline="Submission is likely fine.")),
    "medical-necessity": lambda p: edited(
        p, lambda r: r["items"][0].update(action="CPAP is medically necessary here.")
    ),
    "recommendation": lambda p: edited(
        p, lambda r: r["items"][0].update(action="We recommend starting CPAP.")
    ),
    "says-met": lambda p: edited(
        p, lambda r: r["items"][0].update(action="This requirement is met already.")
    ),
    "other-item": lambda p: edited(
        p, lambda r: r["items"][0].update(action="See C6 for the same issue.")
    ),
    "unknown-item": lambda p: edited(p, lambda r: r.update(headline="Check C9 first.")),
    "too-long": lambda p: edited(p, lambda r: r["items"][0].update(action="word " * 60)),
}


EXPECTED_PROBLEM = {
    "not-json": "required JSON shape",
    "extra-field": "required JSON shape",
    "status-changed": "do not match",
    "item-dropped": "do not match",
    "met-item-added": "do not match",
    "patient-number": "number 22.7 is not in the payload",
    "date": "contains a date",
    "approval": "mentions approval",
    "likelihood": "predicts an outcome",
    "medical-necessity": "judges medical necessity",
    "recommendation": "gives a recommendation",
    "says-met": "says a not-met item is met",
    "other-item": "refers to another item",
    "unknown-item": "unknown item C9",
    "too-long": "too long",
}


def test_every_bad_reply_kind_has_an_expected_problem() -> None:
    assert set(EXPECTED_PROBLEM) == set(BAD_REPLIES)


@pytest.mark.parametrize("kind", sorted(BAD_REPLIES))
def test_bad_replies_are_rejected_and_the_template_is_used(kind: str) -> None:
    """Each bad reply must fail for its own reason, not only because another rule fired."""
    payload = payload_for("D05")  # C1 not met, C2 and C3 need review, C4 not met, C5, C6
    raw = BAD_REPLIES[kind](payload)
    _, problems = validate_note_text(raw, payload)
    assert any(EXPECTED_PROBLEM[kind] in problem for problem in problems), (kind, problems)
    client = FakeClient(raw)
    result = generate_note(payload, WORDING, client, approved_sha256=payload_sha256(payload))
    assert result.source == "template" and result.fallback_reason, kind


# ---------- template fallback ----------


def test_template_note_passes_the_validator_for_every_dev_case() -> None:
    """EVAL_PLAN W3: the fallback is always a correct note."""
    for case_id in CASES:
        payload = payload_for(case_id)
        assert validate_note(template_note(payload, WORDING), payload) == [], case_id


def test_template_note_lists_exactly_the_items_needing_attention() -> None:
    payload = payload_for("D01")  # complete record: only the attestation remains
    note = template_note(payload, WORDING)
    assert [(i.link_id, i.status) for i in note.items] == [("C6", "attestation_required")]
    assert note.headline == "1 item needs attention before this request is submitted."
    assert render_note(note).startswith("1 item needs attention")


# ---------- the schema sent to the API ----------


def test_note_schema_uses_only_supported_features_and_no_patient_data() -> None:
    unsupported = {"maxLength", "minLength", "minimum", "maximum", "maxItems", "pattern"}

    def walk(node) -> None:
        if isinstance(node, dict):
            assert not unsupported & set(node), node
            if node.get("type") == "object":
                assert node.get("additionalProperties") is False, node
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(NOTE_SCHEMA)
    enums = NOTE_SCHEMA["properties"]["items"]["items"]["properties"]
    assert enums["link_id"]["enum"] == ["C1", "C2", "C3", "C4", "C5", "C6"]
