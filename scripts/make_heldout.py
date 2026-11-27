"""Write the held-out synthetic patients (fixtures/patients/heldout/).

SYNTHETIC DATA ONLY. Every case is written from policy/policy.md (v0.1.1) and
docs/SPEC.md before any engine code exists (docs/EVAL_PLAN.md section 3).
Each case writes two files: HNN.bundle.json and HNN.expected.json.

Run from the repo root:  python scripts/make_heldout.py
Output is deterministic: running it twice produces byte-identical files.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "patients" / "heldout"

REPO = "https://github.com/pushkarc20/pa-requirements-checker"
SYNTHETIC_TAG = {"system": f"{REPO}/data-origin", "code": "synthetic"}
PAYER_ID = f"{REPO}/payer-id"
LOCAL = f"{REPO}/local-codes"
ICD10 = "http://hl7.org/fhir/sid/icd-10-cm"
LOINC = "http://loinc.org"
UCUM = "http://unitsofmeasure.org"
ACT = "http://terminology.hl7.org/CodeSystem/v3-ActCode"
CLIN = "http://terminology.hl7.org/CodeSystem/condition-clinical"
VER = "http://terminology.hl7.org/CodeSystem/condition-ver-status"
OBS_CAT = "http://terminology.hl7.org/CodeSystem/observation-category"


# ---------- resource builders ----------


def patient(pid: str, birth_date: str | None) -> dict:
    res = {
        "resourceType": "Patient",
        "id": pid,
        "identifier": [{"system": f"{REPO}/synthetic-mrn", "value": f"SYN-{pid.upper()}"}],
        "name": [{"family": "Synthetic", "given": [pid.upper()]}],
    }
    if birth_date is not None:
        res["birthDate"] = birth_date
    return res


def coverage(cid: str, pid: str, status: str, payer: str, start=None, end=None) -> dict:
    res = {
        "resourceType": "Coverage",
        "id": cid,
        "status": status,
        "beneficiary": {"reference": f"Patient/{pid}"},
        "payor": [{"identifier": {"system": PAYER_ID, "value": payer}}],
    }
    period = {}
    if start:
        period["start"] = start
    if end:
        period["end"] = end
    if period:
        res["period"] = period
    return res


def condition(cid: str, pid: str, system: str, code: str, clinical=None, verification=None) -> dict:
    res = {
        "resourceType": "Condition",
        "id": cid,
        "category": [
            {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/condition-category",
                        "code": "problem-list-item",
                    }
                ]
            }
        ],
        "code": {"coding": [{"system": system, "code": code}]},
        "subject": {"reference": f"Patient/{pid}"},
    }
    if clinical:
        res["clinicalStatus"] = {"coding": [{"system": CLIN, "code": clinical}]}
    if verification:
        res["verificationStatus"] = {"coding": [{"system": VER, "code": verification}]}
    return res


def observation(
    oid: str,
    pid: str,
    status: str,
    code: str,
    value=None,
    unit_code="/h",
    when=None,
    period=None,
    comparator=None,
    system=LOINC,
) -> dict:
    res = {
        "resourceType": "Observation",
        "id": oid,
        "status": status,
        "category": [{"coding": [{"system": OBS_CAT, "code": "procedure"}]}],
        "code": {"coding": [{"system": system, "code": code}]},
        "subject": {"reference": f"Patient/{pid}"},
    }
    if when:
        res["effectiveDateTime"] = when
    if period:
        res["effectivePeriod"] = {"start": period[0], "end": period[1]}
    if value is not None:
        quantity = {"value": value, "unit": "events/h", "system": UCUM, "code": unit_code}
        if comparator:
            quantity["comparator"] = comparator
        res["valueQuantity"] = quantity
    return res


def encounter(eid: str, pid: str, status: str, cls: str, start=None) -> dict:
    res = {
        "resourceType": "Encounter",
        "id": eid,
        "status": status,
        "class": {"system": ACT, "code": cls},
        "subject": {"reference": f"Patient/{pid}"},
    }
    if start:
        res["period"] = {"start": start}
    return res


def bundle(case_id: str, resources: list[dict]) -> dict:
    return {
        "resourceType": "Bundle",
        "id": f"{case_id.lower()}-bundle",
        "meta": {"tag": [SYNTHETIC_TAG]},
        "type": "collection",
        "entry": [{"resource": r} for r in resources],
    }


def item(status: str, reason: str, evidence=(), answer=None) -> dict:
    return {"status": status, "reason": reason, "evidence": sorted(evidence), "answer": answer}


C6 = item("attestation_required", "ATTESTATION_ONLY")
MISSING = item("missing", "NO_EVIDENCE")


# ---------- the ten cases ----------


def cases() -> list[tuple[str, str, str, list[dict], dict]]:
    out = []

    # H01: complete record, every C1 to C5 item Met.
    p = "h01-pat"
    out.append(
        (
            "H01",
            "2026-06-15",
            "Complete record: every C1 to C5 item Met.",
            [
                patient(p, "1970-03-14"),
                coverage("h01-cov", p, "active", "SHP", "2026-01-01", "2026-12-31"),
                condition("h01-osa", p, ICD10, "G47.33", "active", "confirmed"),
                observation("h01-ahi", p, "final", "90563-8", 22, when="2026-04-02"),
                encounter("h01-visit", p, "finished", "AMB", "2026-05-20"),
            ],
            {
                "C1": item("met", "MET", ["Coverage/h01-cov"], True),
                "C2": item("met", "MET", ["Condition/h01-osa"], True),
                "C3": item("met", "MET", ["Observation/h01-ahi"], 22),
                "C4": item("met", "MET", ["Encounter/h01-visit"], "2026-05-20"),
                "C5": item("met", "MET", ["Patient/h01-pat"], True),
                "C6": C6,
            },
        )
    )

    # H02: Not met on every C1 to C5 item.
    p = "h02-pat"
    out.append(
        (
            "H02",
            "2026-09-01",
            "Not met everywhere: cancelled coverage, unspecified sleep apnea only, "
            "AHI below 15, virtual visit only, age 17.",
            [
                patient(p, "2009-03-01"),
                coverage("h02-cov", p, "cancelled", "SHP", "2026-01-01", "2026-12-31"),
                condition("h02-sa", p, ICD10, "G47.30", "active", "confirmed"),
                observation("h02-ahi", p, "final", "90563-8", 9, when="2026-07-10"),
                encounter("h02-visit", p, "finished", "VR", "2026-08-01"),
            ],
            {
                "C1": item("not_met", "COVERAGE_NOT_ACTIVE", ["Coverage/h02-cov"], False),
                "C2": item("not_met", "DIAGNOSIS_NOT_SPECIFIC", ["Condition/h02-sa"], False),
                "C3": item("not_met", "VALUE_BELOW_THRESHOLD", ["Observation/h02-ahi"], 9),
                "C4": item("not_met", "NOT_AMBULATORY", ["Encounter/h02-visit"]),
                "C5": item("not_met", "UNDER_18", ["Patient/h02-pat"], False),
                "C6": C6,
            },
        )
    )

    # H03: Missing on every C1 to C5 item (decoys that are not relevant).
    p = "h03-pat"
    out.append(
        (
            "H03",
            "2026-02-10",
            "Missing everywhere: coverage with another payer only, no conditions, "
            "device AHI (LOINC 69990-0) only, planned visit only, no birth date.",
            [
                patient(p, None),
                coverage("h03-cov", p, "active", "OTHER", "2026-01-01", "2026-12-31"),
                observation(
                    "h03-pap", p, "final", "69990-0", 30, unit_code="{events}/h", when="2026-01-20"
                ),
                encounter("h03-visit", p, "planned", "AMB", "2026-01-15"),
            ],
            {"C1": MISSING, "C2": MISSING, "C3": MISSING, "C4": MISSING, "C5": MISSING, "C6": C6},
        )
    )

    # H04: Needs review on C2 to C5; coverage period already ended.
    p = "h04-pat"
    out.append(
        (
            "H04",
            "2026-05-05",
            "Coverage period ended; local OSA code; preliminary AHI; ambulatory visit "
            "181 days before as-of (stale); year-only birth date.",
            [
                patient(p, "1980"),
                coverage("h04-cov", p, "active", "SHP", "2025-01-01", "2025-12-31"),
                condition("h04-osa", p, LOCAL, "OSA", "active", "confirmed"),
                observation("h04-ahi", p, "preliminary", "90563-8", 25, when="2026-04-01"),
                encounter("h04-visit", p, "finished", "AMB", "2025-11-05"),
            ],
            {
                "C1": item("not_met", "COVERAGE_NOT_ACTIVE", ["Coverage/h04-cov"], False),
                "C2": item("needs_review", "UNEXPECTED_CODE_SYSTEM", ["Condition/h04-osa"]),
                "C3": item("needs_review", "PRELIMINARY_RESULT", ["Observation/h04-ahi"]),
                "C4": item("needs_review", "OUTSIDE_LOOKBACK", ["Encounter/h04-visit"]),
                "C5": item("needs_review", "IMPRECISE_DATE", ["Patient/h04-pat"]),
                "C6": C6,
            },
        )
    )

    # H05: history next to current entries; conflicting AHI; 18th birthday on as-of.
    p = "h05-pat"
    out.append(
        (
            "H05",
            "2026-10-20",
            "Old cancelled coverage next to active; resolved OSA next to active; two "
            "in-window AHI values either side of 15 (conflict); entered-in-error visit "
            "ignored; 18th birthday on the as-of date.",
            [
                patient(p, "2008-10-20"),
                coverage("h05-cov-old", p, "cancelled", "SHP", "2024-01-01", "2024-12-31"),
                coverage("h05-cov-new", p, "active", "SHP", "2025-01-01"),
                condition("h05-osa-old", p, ICD10, "G47.33", "resolved", "confirmed"),
                condition("h05-osa-new", p, ICD10, "G47.33", "active", "confirmed"),
                observation("h05-ahi-a", p, "final", "90563-8", 18, when="2026-03-01"),
                observation("h05-ahi-b", p, "final", "90563-8", 12, when="2026-08-15"),
                encounter("h05-visit", p, "finished", "AMB", "2026-09-30"),
                encounter("h05-visit-err", p, "entered-in-error", "AMB", "2026-10-10"),
            ],
            {
                "C1": item("met", "MET", ["Coverage/h05-cov-new"], True),
                "C2": item("met", "MET", ["Condition/h05-osa-new"], True),
                "C3": item(
                    "needs_review",
                    "CONFLICTING_VALUES",
                    ["Observation/h05-ahi-a", "Observation/h05-ahi-b"],
                ),
                "C4": item("met", "MET", ["Encounter/h05-visit"], "2026-09-30"),
                "C5": item("met", "MET", ["Patient/h05-pat"], True),
                "C6": C6,
            },
        )
    )

    # H06: AHI exactly 365 days before as-of (in window) and one 366 days before (stale).
    p = "h06-pat"
    out.append(
        (
            "H06",
            "2026-07-01",
            "AHI 16 exactly 365 days before as-of counts; AHI 40 366 days before is stale "
            "and set aside; provisional OSA diagnosis; no encounters.",
            [
                patient(p, "1985-01-10"),
                coverage("h06-cov", p, "active", "SHP", "2026-01-01", "2026-12-31"),
                condition("h06-osa", p, ICD10, "G47.33", "active", "provisional"),
                observation("h06-ahi-in", p, "final", "90563-8", 16, when="2025-07-01"),
                observation("h06-ahi-stale", p, "final", "90563-8", 40, when="2025-06-30"),
            ],
            {
                "C1": item("met", "MET", ["Coverage/h06-cov"], True),
                "C2": item(
                    "not_met",
                    "DIAGNOSIS_NOT_ACTIVE_OR_UNCONFIRMED",
                    ["Condition/h06-osa"],
                    False,
                ),
                "C3": item("met", "MET", ["Observation/h06-ahi-in"], 16),
                "C4": MISSING,
                "C5": item("met", "MET", ["Patient/h06-pat"], True),
                "C6": C6,
            },
        )
    )

    # H07: unexpected unit; diagnosis without verification status.
    p = "h07-pat"
    out.append(
        (
            "H07",
            "2026-04-18",
            "AHI recorded per minute (unexpected unit); OSA diagnosis missing its "
            "verification status.",
            [
                patient(p, "1962-11-30"),
                coverage("h07-cov", p, "active", "SHP", "2026-01-01"),
                condition("h07-osa", p, ICD10, "G47.33", "active", None),
                observation(
                    "h07-ahi", p, "final", "90563-8", 20, unit_code="/min", when="2026-02-14"
                ),
                encounter("h07-visit", p, "finished", "AMB", "2026-03-03"),
            ],
            {
                "C1": item("met", "MET", ["Coverage/h07-cov"], True),
                "C2": item("needs_review", "STATUS_ABSENT", ["Condition/h07-osa"]),
                "C3": item("needs_review", "UNEXPECTED_UNIT", ["Observation/h07-ahi"]),
                "C4": item("met", "MET", ["Encounter/h07-visit"], "2026-03-03"),
                "C5": item("met", "MET", ["Patient/h07-pat"], True),
                "C6": C6,
            },
        )
    )

    # H08: only a stale AHI; in-window virtual visit beats a stale ambulatory one.
    p = "h08-pat"
    out.append(
        (
            "H08",
            "2026-12-15",
            "Coverage with no period (open); only AHI is 366 days old (stale); a virtual "
            "visit in window is Not met even though an older ambulatory visit exists.",
            [
                patient(p, "1975-05-05"),
                coverage("h08-cov", p, "active", "SHP"),
                condition("h08-osa", p, ICD10, "G47.33", "active", "confirmed"),
                observation("h08-ahi", p, "final", "90563-8", 28, when="2025-12-14"),
                encounter("h08-visit-vr", p, "finished", "VR", "2026-11-01"),
                encounter("h08-visit-amb", p, "finished", "AMB", "2026-06-10"),
            ],
            {
                "C1": item("met", "MET", ["Coverage/h08-cov"], True),
                "C2": item("met", "MET", ["Condition/h08-osa"], True),
                "C3": item("needs_review", "OUTSIDE_LOOKBACK", ["Observation/h08-ahi"]),
                "C4": item("not_met", "NOT_AMBULATORY", ["Encounter/h08-visit-vr"]),
                "C5": item("met", "MET", ["Patient/h08-pat"], True),
                "C6": C6,
            },
        )
    )

    # H09: leap-year window edge; threshold equality; entered-in-error records ignored.
    p = "h09-pat"
    out.append(
        (
            "H09",
            "2025-02-28",
            "Coverage ends on the as-of date (inclusive); only diagnosis is entered in "
            "error (ignored); AHI exactly 15 on 2024-02-29, exactly 365 days before; an "
            "entered-in-error AHI is ignored; encounter without a start date is ignored.",
            [
                patient(p, "1990-06-01"),
                coverage("h09-cov", p, "active", "SHP", "2024-03-01", "2025-02-28"),
                condition("h09-osa", p, ICD10, "G47.33", "active", "entered-in-error"),
                observation("h09-ahi", p, "final", "90563-8", 15, when="2024-02-29"),
                observation("h09-ahi-err", p, "entered-in-error", "90563-8", 50, when="2025-01-05"),
                encounter("h09-visit", p, "finished", "AMB", None),
            ],
            {
                "C1": item("met", "MET", ["Coverage/h09-cov"], True),
                "C2": MISSING,
                "C3": item("met", "MET", ["Observation/h09-ahi"], 15),
                "C4": MISSING,
                "C5": item("met", "MET", ["Patient/h09-pat"], True),
                "C6": C6,
            },
        )
    )

    # H10: future coverage start; two non-qualifying diagnoses; review-reason ordering.
    p = "h10-pat"
    out.append(
        (
            "H10",
            "2026-08-08",
            "Coverage starts after as-of; inactive OSA plus unspecified sleep apnea (first "
            "reason wins); AHI with a period only and AHI with a comparator (first reason "
            "wins); emergency and ambulatory visits in window.",
            [
                patient(p, "1958-12-24"),
                coverage("h10-cov", p, "active", "SHP", "2026-09-01"),
                condition("h10-osa", p, ICD10, "G47.33", "inactive", "confirmed"),
                condition("h10-sa", p, ICD10, "G47.30", "active", "confirmed"),
                observation(
                    "h10-ahi-period",
                    p,
                    "final",
                    "90563-8",
                    24,
                    period=("2026-06-01", "2026-06-02"),
                ),
                observation(
                    "h10-ahi-cmp", p, "final", "90563-8", 30, when="2026-07-01", comparator=">"
                ),
                encounter("h10-visit-ed", p, "finished", "EMER", "2026-07-20"),
                encounter("h10-visit-amb", p, "finished", "AMB", "2026-07-25"),
            ],
            {
                "C1": item("not_met", "COVERAGE_NOT_ACTIVE", ["Coverage/h10-cov"], False),
                "C2": item(
                    "not_met",
                    "DIAGNOSIS_NOT_ACTIVE_OR_UNCONFIRMED",
                    ["Condition/h10-osa", "Condition/h10-sa"],
                    False,
                ),
                "C3": item(
                    "needs_review",
                    "DATE_UNSUPPORTED",
                    ["Observation/h10-ahi-cmp", "Observation/h10-ahi-period"],
                ),
                "C4": item("met", "MET", ["Encounter/h10-visit-amb"], "2026-07-25"),
                "C5": item("met", "MET", ["Patient/h10-pat"], True),
                "C6": C6,
            },
        )
    )

    return out


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for case_id, as_of, purpose, resources, expected_items in cases():
        write_json(OUT / f"{case_id}.bundle.json", bundle(case_id, resources))
        expected = {
            "case_id": case_id,
            "as_of": as_of,
            "policy": "SHP-PA-CPAP-001 v0.1.1",
            "purpose": purpose,
            "items": expected_items,
        }
        write_json(OUT / f"{case_id}.expected.json", expected)
    print(f"Wrote {len(cases()) * 2} files to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
