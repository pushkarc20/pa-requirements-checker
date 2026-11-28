"""Allow-list parser: synthetic FHIR R4 Bundle in, ParsedRecord out.

Only the fields listed here are ever read. Everything else in the Bundle (narrative,
notes, names, addresses, identifiers other than the payer's, display text, other
resource types) is never copied (docs/SPEC.md section 4.1). Problems with the
Bundle as a whole raise BundleRejected and produce no partial output.
"""

import json
from decimal import Decimal
from pathlib import Path
from typing import Any

from pacheck.models import (
    Coding,
    ConditionInfo,
    CoverageInfo,
    EncounterInfo,
    ObservationInfo,
    ParsedRecord,
    PatientInfo,
)

SYNTHETIC_TAG = {
    "system": "https://github.com/pushkarc20/pa-requirements-checker/data-origin",
    "code": "synthetic",
}
CONDITION_CLINICAL = "http://terminology.hl7.org/CodeSystem/condition-clinical"
CONDITION_VER_STATUS = "http://terminology.hl7.org/CodeSystem/condition-ver-status"


class BundleRejected(ValueError):
    """The Bundle cannot be processed; nothing is returned."""


# ---------- small, type-checked readers ----------


def _obj(parent: dict, key: str) -> dict | None:
    value = parent.get(key)
    if value is None:
        return None
    if not isinstance(value, dict):
        raise BundleRejected(f"'{key}' must be an object")
    return value


def _list(parent: dict, key: str) -> list:
    value = parent.get(key)
    if value is None:
        return []
    if not isinstance(value, list):
        raise BundleRejected(f"'{key}' must be a list")
    return value


def _str(parent: dict, key: str) -> str | None:
    value = parent.get(key)
    if value is None:
        return None
    if not isinstance(value, str):
        raise BundleRejected(f"'{key}' must be a string")
    return value


def _coding(raw: Any) -> Coding:
    if not isinstance(raw, dict):
        raise BundleRejected("a coding must be an object")
    return Coding(system=_str(raw, "system"), code=_str(raw, "code"))


def _codings(concept: dict | None) -> tuple[Coding, ...]:
    """system and code of each coding in a CodeableConcept; its text is never read."""
    if concept is None:
        return ()
    return tuple(_coding(c) for c in _list(concept, "coding"))


def _status_code(concept: dict | None, system: str) -> str | None:
    for coding in _codings(concept):
        if coding.system == system:
            return coding.code
    return None


def _decimal(raw: Any) -> Decimal | None:
    if raw is None:
        return None
    if isinstance(raw, bool) or not isinstance(raw, int | float | Decimal):
        raise BundleRejected("valueQuantity.value must be a number")
    return raw if isinstance(raw, Decimal) else Decimal(str(raw))


# ---------- per-resource readers ----------


def _patient(res: dict) -> PatientInfo:
    return PatientInfo(id=res["id"], birth_date=_str(res, "birthDate"))


def _coverage(res: dict) -> CoverageInfo:
    payor_ids = []
    for ref in _list(res, "payor"):
        if not isinstance(ref, dict):
            raise BundleRejected("Coverage.payor entries must be objects")
        identifier = _obj(ref, "identifier")
        if identifier is not None:
            payor_ids.append(
                Coding(system=_str(identifier, "system"), code=_str(identifier, "value"))
            )
    period = _obj(res, "period") or {}
    return CoverageInfo(
        id=res["id"],
        status=_str(res, "status"),
        payor_identifiers=tuple(payor_ids),
        period_start=_str(period, "start"),
        period_end=_str(period, "end"),
    )


def _condition(res: dict) -> ConditionInfo:
    return ConditionInfo(
        id=res["id"],
        codings=_codings(_obj(res, "code")),
        clinical_status=_status_code(_obj(res, "clinicalStatus"), CONDITION_CLINICAL),
        verification_status=_status_code(_obj(res, "verificationStatus"), CONDITION_VER_STATUS),
    )


def _observation(res: dict) -> ObservationInfo:
    quantity = _obj(res, "valueQuantity") or {}
    has_unit = "system" in quantity or "code" in quantity
    return ObservationInfo(
        id=res["id"],
        status=_str(res, "status"),
        codings=_codings(_obj(res, "code")),
        effective_date_time=_str(res, "effectiveDateTime"),
        has_effective_period=_obj(res, "effectivePeriod") is not None,
        value=_decimal(quantity.get("value")),
        value_comparator=_str(quantity, "comparator"),
        unit=Coding(system=_str(quantity, "system"), code=_str(quantity, "code"))
        if has_unit
        else None,
    )


def _encounter(res: dict) -> EncounterInfo:
    raw_class = _obj(res, "class")
    period = _obj(res, "period") or {}
    return EncounterInfo(
        id=res["id"],
        status=_str(res, "status"),
        encounter_class=_coding(raw_class) if raw_class is not None else None,
        period_start=_str(period, "start"),
    )


READERS = {
    "Patient": _patient,
    "Coverage": _coverage,
    "Condition": _condition,
    "Observation": _observation,
    "Encounter": _encounter,
}


# ---------- entry points ----------


def parse_bundle(data: Any) -> ParsedRecord:
    """Validate the Bundle and copy only allow-listed fields into a ParsedRecord."""
    if not isinstance(data, dict) or data.get("resourceType") != "Bundle":
        raise BundleRejected("input is not a FHIR Bundle")
    if data.get("type") != "collection":
        raise BundleRejected("Bundle.type must be 'collection'")
    meta = _obj(data, "meta") or {}
    if SYNTHETIC_TAG not in _list(meta, "tag"):
        raise BundleRejected("Bundle is not tagged as synthetic data; refusing to process")

    parsed: dict[str, list] = {name: [] for name in READERS}
    seen: set[str] = set()
    for entry in _list(data, "entry"):
        if not isinstance(entry, dict):
            raise BundleRejected("Bundle.entry items must be objects")
        res = _obj(entry, "resource")
        if res is None:
            continue
        rtype = res.get("resourceType")
        if rtype not in READERS:
            continue  # other resource types are never read
        rid = res.get("id")
        if not isinstance(rid, str) or not rid:
            raise BundleRejected(f"a {rtype} has no id, so it could not be cited as evidence")
        key = f"{rtype}/{rid}"
        if key in seen:
            raise BundleRejected(f"duplicate resource {key}")
        seen.add(key)
        parsed[rtype].append(READERS[rtype](res))

    if len(parsed["Patient"]) > 1:
        raise BundleRejected("more than one Patient in the Bundle")

    def by_id(items: list) -> tuple:
        return tuple(sorted(items, key=lambda item: item.id))

    return ParsedRecord(
        patient=parsed["Patient"][0] if parsed["Patient"] else None,
        coverages=by_id(parsed["Coverage"]),
        conditions=by_id(parsed["Condition"]),
        observations=by_id(parsed["Observation"]),
        encounters=by_id(parsed["Encounter"]),
    )


def load_bundle(path: Path) -> ParsedRecord:
    """Read a Bundle from a JSON file (decimals kept exact) and parse it."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)
    except json.JSONDecodeError as exc:
        raise BundleRejected(f"not valid JSON: {exc.msg}") from exc
    return parse_bundle(data)
