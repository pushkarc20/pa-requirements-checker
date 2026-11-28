"""Allow-list parser: rejection rules, field copying, and privacy by construction.

These tests use small inline bundles only. The held-out set is never used while
building (docs/EVAL_PLAN.md section 7).
"""

import copy
import json
from decimal import Decimal

import pytest
from pydantic import ValidationError

from pacheck.models import Coding, PatientInfo
from pacheck.parse import SYNTHETIC_TAG, BundleRejected, load_bundle, parse_bundle

CANARY = "CANARY-7f3a"  # planted in every field the parser must never read


def make_bundle(*resources: dict) -> dict:
    return {
        "resourceType": "Bundle",
        "meta": {"tag": [dict(SYNTHETIC_TAG)]},
        "type": "collection",
        "entry": [{"resource": r} for r in resources],
    }


def canary_bundle() -> dict:
    """Every resource carries free text, names, identifiers and display text."""
    narrative = {"status": "generated", "div": f"<div>{CANARY} narrative</div>"}
    note = [{"text": f"{CANARY} note", "authorString": f"{CANARY} author"}]
    return make_bundle(
        {
            "resourceType": "Patient",
            "id": "p1",
            "text": narrative,
            "identifier": [{"system": "urn:mrn", "value": f"{CANARY}-mrn"}],
            "name": [{"family": f"{CANARY}-family", "given": [f"{CANARY}-given"]}],
            "telecom": [{"system": "phone", "value": f"{CANARY}-phone"}],
            "address": [{"line": [f"{CANARY} street"], "city": f"{CANARY}-city"}],
            "birthDate": "1970-03-14",
        },
        {
            "resourceType": "Coverage",
            "id": "cov1",
            "text": narrative,
            "status": "active",
            "subscriberId": f"{CANARY}-subscriber",
            "identifier": [{"value": f"{CANARY}-member"}],
            "payor": [
                {
                    "identifier": {"system": "urn:payer", "value": "SHP"},
                    "display": f"{CANARY} payer name",
                    "reference": f"Organization/{CANARY}",
                }
            ],
        },
        {
            "resourceType": "Condition",
            "id": "c1",
            "text": narrative,
            "note": note,
            "code": {
                "coding": [{"system": "urn:icd", "code": "G47.33", "display": f"{CANARY} dx"}],
                "text": f"{CANARY} condition text",
            },
            "clinicalStatus": {"text": f"{CANARY} status text"},
        },
        {
            "resourceType": "Observation",
            "id": "o1",
            "text": narrative,
            "note": note,
            "status": "final",
            "code": {"coding": [{"system": "http://loinc.org", "code": "90563-8"}]},
            "effectiveDateTime": "2026-04-02",
            "valueQuantity": {
                "value": 22,
                "unit": f"{CANARY} unit text",
                "system": "http://unitsofmeasure.org",
                "code": "/h",
            },
            "interpretation": [{"text": f"{CANARY} interpretation"}],
        },
        {
            "resourceType": "Observation",
            "id": "o2",
            "status": "final",
            "code": {"coding": [{"system": "http://loinc.org", "code": "90563-8"}]},
            "valueString": f"{CANARY} free-text result",
        },
        {
            "resourceType": "Encounter",
            "id": "e1",
            "text": narrative,
            "status": "finished",
            "class": {"system": "urn:act", "code": "AMB", "display": f"{CANARY} class"},
            "reasonCode": [{"text": f"{CANARY} reason"}],
            "period": {"start": "2026-05-20"},
        },
        {
            "resourceType": "DocumentReference",
            "id": "d1",
            "content": [{"attachment": {"data": CANARY, "title": f"{CANARY} title"}}],
        },
    )


# ---------- rejection ----------


@pytest.mark.parametrize(
    "mutate",
    [
        lambda b: b.update(resourceType="Patient"),
        lambda b: b.update(type="transaction"),
        lambda b: b.pop("meta"),
        lambda b: b["meta"].update(tag=[]),
        lambda b: b["meta"]["tag"][0].update(code="real"),
        lambda b: b["meta"]["tag"][0].update(system="urn:other"),
    ],
    ids=["not-a-bundle", "wrong-type", "no-meta", "no-tag", "wrong-code", "wrong-system"],
)
def test_rejects_bundles_that_are_not_tagged_synthetic_collections(mutate) -> None:
    bundle = make_bundle()
    mutate(bundle)
    with pytest.raises(BundleRejected):
        parse_bundle(bundle)


def test_rejects_non_object_input() -> None:
    with pytest.raises(BundleRejected):
        parse_bundle(["not", "a", "bundle"])


def test_rejects_resource_without_id() -> None:
    with pytest.raises(BundleRejected):
        parse_bundle(make_bundle({"resourceType": "Condition"}))


def test_rejects_duplicate_resource_ids() -> None:
    res = {"resourceType": "Encounter", "id": "e1", "status": "finished"}
    with pytest.raises(BundleRejected):
        parse_bundle(make_bundle(res, dict(res)))


def test_rejects_more_than_one_patient() -> None:
    with pytest.raises(BundleRejected):
        parse_bundle(
            make_bundle(
                {"resourceType": "Patient", "id": "p1"}, {"resourceType": "Patient", "id": "p2"}
            )
        )


def test_rejects_wrongly_typed_fields() -> None:
    with pytest.raises(BundleRejected):
        parse_bundle(make_bundle({"resourceType": "Encounter", "id": "e1", "status": 7}))
    with pytest.raises(BundleRejected):
        parse_bundle(
            make_bundle(
                {"resourceType": "Observation", "id": "o1", "valueQuantity": {"value": True}}
            )
        )


def test_rejects_invalid_json_file(tmp_path) -> None:
    path = tmp_path / "bad.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(BundleRejected):
        load_bundle(path)


def test_rejection_does_not_modify_the_input() -> None:
    bundle = canary_bundle()
    bundle["meta"]["tag"] = []
    before = copy.deepcopy(bundle)
    with pytest.raises(BundleRejected):
        parse_bundle(bundle)
    assert bundle == before


# ---------- copying the allow-listed fields ----------


def test_copies_the_allow_listed_fields() -> None:
    record = parse_bundle(canary_bundle())
    assert record.patient == PatientInfo(id="p1", birth_date="1970-03-14")
    (cov,) = record.coverages
    assert cov.status == "active"
    assert cov.payor_identifiers == (Coding(system="urn:payer", code="SHP"),)
    (cond,) = record.conditions
    assert cond.codings == (Coding(system="urn:icd", code="G47.33"),)
    assert cond.clinical_status is None  # only a coding from the HL7 system counts
    obs = {o.id: o for o in record.observations}
    assert obs["o1"].value == Decimal("22")
    assert obs["o1"].unit == Coding(system="http://unitsofmeasure.org", code="/h")
    assert obs["o1"].effective_date_time == "2026-04-02"
    assert obs["o2"].value is None  # valueString is never read
    (enc,) = record.encounters
    assert enc.encounter_class == Coding(system="urn:act", code="AMB")
    assert enc.period_start == "2026-05-20"


def test_condition_statuses_read_from_hl7_systems() -> None:
    record = parse_bundle(
        make_bundle(
            {
                "resourceType": "Condition",
                "id": "c1",
                "clinicalStatus": {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/condition-clinical",
                            "code": "active",
                        }
                    ]
                },
                "verificationStatus": {
                    "coding": [
                        {
                            "system": "http://terminology.hl7.org/CodeSystem/condition-ver-status",
                            "code": "confirmed",
                        }
                    ]
                },
            }
        )
    )
    (cond,) = record.conditions
    assert (cond.clinical_status, cond.verification_status) == ("active", "confirmed")


def test_effective_period_is_flagged_not_copied() -> None:
    record = parse_bundle(
        make_bundle(
            {
                "resourceType": "Observation",
                "id": "o1",
                "effectivePeriod": {"start": "2026-06-01", "end": "2026-06-02"},
            }
        )
    )
    (obs,) = record.observations
    assert obs.has_effective_period is True
    assert obs.effective_date_time is None


def test_decimal_values_are_exact_when_loaded_from_a_file(tmp_path) -> None:
    bundle = make_bundle({"resourceType": "Observation", "id": "o1", "valueQuantity": {"value": 0}})
    text = json.dumps(bundle).replace('"value": 0', '"value": 14.95')
    path = tmp_path / "b.json"
    path.write_text(text, encoding="utf-8")
    (obs,) = load_bundle(path).observations
    assert obs.value == Decimal("14.95")


def test_other_resource_types_are_ignored() -> None:
    record = parse_bundle(canary_bundle())
    assert not hasattr(record, "document_references")
    dumped = record.model_dump_json()
    assert "DocumentReference" not in dumped and "d1" not in dumped


def test_output_is_sorted_by_id_for_determinism() -> None:
    record = parse_bundle(
        make_bundle(
            {"resourceType": "Encounter", "id": "e2"}, {"resourceType": "Encounter", "id": "e1"}
        )
    )
    assert [e.id for e in record.encounters] == ["e1", "e2"]


# ---------- privacy by construction ----------


def test_no_free_text_names_or_identifiers_survive_parsing() -> None:
    """SPEC 11: narrative, notes, names, identifiers and display text never get through."""
    record = parse_bundle(canary_bundle())
    assert CANARY not in record.model_dump_json()
    assert CANARY not in repr(record)


def test_models_reject_extra_fields_and_are_frozen() -> None:
    with pytest.raises(ValidationError):
        PatientInfo(id="p1", name="Someone")
    patient = PatientInfo(id="p1")
    with pytest.raises(ValidationError):
        patient.birth_date = "1970-01-01"
