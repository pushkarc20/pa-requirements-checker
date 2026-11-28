"""The model payload: wording coverage, strict schema, and the canary privacy test."""

import json
from datetime import date
from pathlib import Path

import pytest
from pydantic import ValidationError

from pacheck.engine import evaluate
from pacheck.outputs import gap_report
from pacheck.parse import SYNTHETIC_TAG, load_bundle, parse_bundle
from pacheck.payload import (
    NotePayload,
    PayloadError,
    PayloadItem,
    build_payload,
    load_wording,
    payload_json,
    payload_sha256,
)
from pacheck.rules import load_policy

ROOT = Path(__file__).resolve().parents[1]
DEV_DIR = ROOT / "fixtures" / "patients" / "dev"
POLICY = load_policy()
WORDING = load_wording()
CANARY = "CANARY-5d0e"
ICD10 = "http://hl7.org/fhir/sid/icd-10-cm"
CLIN = "http://terminology.hl7.org/CodeSystem/condition-clinical"
VER = "http://terminology.hl7.org/CodeSystem/condition-ver-status"
PAYER = "https://github.com/pushkarc20/pa-requirements-checker/payer-id"


def policy_reason_codes() -> set[str]:
    text = (ROOT / "policy" / "policy.md").read_text(encoding="utf-8")
    section = text.split("## 6. Reason codes", 1)[1].split("## 7.", 1)[0]
    return {token.strip() for token in section.replace("\n", " ").split("·") if token.strip()}


def dev_payload(case_id: str) -> NotePayload:
    expected = json.loads((DEV_DIR / f"{case_id}.expected.json").read_text(encoding="utf-8"))
    record = load_bundle(DEV_DIR / f"{case_id}.bundle.json")
    result = evaluate(record, POLICY, date.fromisoformat(expected["as_of"]))
    return build_payload(gap_report(result, POLICY), POLICY, WORDING)


# ---------- wording coverage ----------


def test_wording_covers_every_item_and_every_policy_reason_code() -> None:
    assert set(WORDING.requirements) == set(POLICY.items)
    assert set(WORDING.reasons) == policy_reason_codes()


def test_every_dev_case_builds_a_payload() -> None:
    for path in sorted(DEV_DIR.glob("*.expected.json")):
        payload = dev_payload(path.name.split(".")[0])
        assert [i.link_id for i in payload.items] == list(POLICY.items)


# ---------- strict schema ----------


def test_payload_items_have_only_the_approved_fields() -> None:
    assert set(PayloadItem.model_fields) == {
        "link_id",
        "requirement",
        "status",
        "reason",
        "explanation",
    }
    assert set(NotePayload.model_fields) == {"policy", "items"}


def test_payload_models_reject_extra_fields_and_bad_values() -> None:
    good = {
        "link_id": "C1",
        "requirement": "r",
        "status": "met",
        "reason": "MET",
        "explanation": "e",
    }
    PayloadItem(**good)
    with pytest.raises(ValidationError):
        PayloadItem(**good, evidence=["Patient/p1"])
    with pytest.raises(ValidationError):
        PayloadItem(**{**good, "link_id": "C9"})
    with pytest.raises(ValidationError):
        PayloadItem(**{**good, "status": "approved"})


def test_unknown_reason_or_item_mismatch_is_refused() -> None:
    report = gap_report(
        evaluate(load_bundle(DEV_DIR / "D01.bundle.json"), POLICY, date(2026, 3, 20)), POLICY
    )
    report["items"][0]["reason"] = "SOMETHING_NEW"
    with pytest.raises(PayloadError):
        build_payload(report, POLICY, WORDING)
    report["items"] = report["items"][1:]
    with pytest.raises(PayloadError):
        build_payload(report, POLICY, WORDING)


def test_serialization_and_hash_are_stable() -> None:
    first, second = dev_payload("D05"), dev_payload("D05")
    assert payload_json(first) == payload_json(second)
    assert payload_sha256(first) == payload_sha256(second)
    assert len(payload_sha256(first)) == 64


# ---------- canary: no patient data can reach the payload ----------


def canary_bundle() -> dict:
    """A patient whose names, ids, values and dates are all unique markers."""
    pid = f"{CANARY}-patient-id"
    subject = {"reference": f"Patient/{pid}"}
    return {
        "resourceType": "Bundle",
        "meta": {"tag": [dict(SYNTHETIC_TAG)]},
        "type": "collection",
        "entry": [
            {
                "resource": {
                    "resourceType": "Patient",
                    "id": pid,
                    "name": [{"family": f"{CANARY}-family", "given": [f"{CANARY}-given"]}],
                    "identifier": [{"system": "urn:mrn", "value": f"{CANARY}-mrn"}],
                    "birthDate": "1971-04-15",
                }
            },
            {
                "resource": {
                    "resourceType": "Coverage",
                    "id": f"{CANARY}-coverage-id",
                    "status": "active",
                    "subscriberId": f"{CANARY}-subscriber",
                    "beneficiary": subject,
                    "payor": [{"identifier": {"system": PAYER, "value": "SHP"}}],
                    "period": {"start": "2025-03-17"},
                }
            },
            {
                "resource": {
                    "resourceType": "Condition",
                    "id": f"{CANARY}-condition-id",
                    "code": {"coding": [{"system": ICD10, "code": "G47.33"}]},
                    "clinicalStatus": {"coding": [{"system": CLIN, "code": "active"}]},
                    "verificationStatus": {"coding": [{"system": VER, "code": "confirmed"}]},
                    "note": [{"text": f"{CANARY} free-text note"}],
                    "subject": subject,
                }
            },
            {
                "resource": {
                    "resourceType": "Observation",
                    "id": f"{CANARY}-observation-id",
                    "status": "final",
                    "code": {"coding": [{"system": "http://loinc.org", "code": "90563-8"}]},
                    "effectiveDateTime": "2026-04-23",
                    "valueQuantity": {
                        "value": 23.7,
                        "system": "http://unitsofmeasure.org",
                        "code": "/h",
                    },
                    "subject": subject,
                }
            },
            {
                "resource": {
                    "resourceType": "Encounter",
                    "id": f"{CANARY}-encounter-id",
                    "status": "finished",
                    "class": {
                        "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                        "code": "AMB",
                    },
                    "period": {"start": "2026-05-29"},
                    "subject": subject,
                }
            },
        ],
    }


def test_no_patient_value_date_id_or_name_reaches_the_payload() -> None:
    """SPEC 11 and D-001: the canary record is fully Met, yet none of it is in the payload."""
    record = parse_bundle(canary_bundle())
    report = gap_report(evaluate(record, POLICY, date(2026, 6, 15)), POLICY)
    assert report["summary"]["met"] == 5  # every item but C6 used patient data
    assert any(CANARY in ref for item in report["items"] for ref in item["evidence"])
    text = payload_json(build_payload(report, POLICY, WORDING))
    for marker in (CANARY, "1971", "04-15", "2025-03-17", "2026-04-23", "23.7", "2026-05-29"):
        assert marker not in text, marker
    assert "2026-06-15" not in text  # the as-of date is not needed by the note either
