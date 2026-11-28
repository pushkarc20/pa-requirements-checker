"""Write the dev set of synthetic patients (fixtures/patients/dev/).

SYNTHETIC DATA ONLY. The dev set is used freely while building the engine
(docs/EVAL_PLAN.md section 2); it never produces headline results. It reuses the
resource builders from make_heldout.py without changing that file, and it covers
edge cases beyond the held-out set (time zones, partial dates, ties, extra codings).

Run from the repo root:  python scripts/make_dev.py
"""

from pathlib import Path

from make_heldout import (
    ICD10,
    LOCAL,
    LOINC,
    PAYER_ID,
    bundle,
    condition,
    coverage,
    encounter,
    item,
    observation,
    patient,
    write_json,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "patients" / "dev"
POLICY = "SHP-PA-CPAP-001 v0.1.1"

C6 = item("attestation_required", "ATTESTATION_ONLY")
MISSING = item("missing", "NO_EVIDENCE")


def met(ref: str | list[str], answer=True) -> dict:
    refs = [ref] if isinstance(ref, str) else ref
    return item("met", "MET", refs, answer)


def without(resource: dict, *keys: str) -> dict:
    for key in keys:
        resource.pop(key, None)
    return resource


def cases() -> list[tuple[str, str, str, list[dict], dict]]:
    out = []

    p = "d01-pat"
    out.append(
        (
            "D01",
            "2026-03-20",
            "Complete record using amended status, decimal AHI and dateTimes with time zones.",
            [
                patient(p, "1981-07-07"),
                coverage("d01-cov", p, "active", "SHP", "2025-07-01", "2026-06-30"),
                condition("d01-osa", p, ICD10, "G47.33", "active", "confirmed"),
                observation(
                    "d01-ahi", p, "amended", "90563-8", 31.5, when="2025-11-11T22:30:00-05:00"
                ),
                encounter("d01-visit", p, "finished", "AMB", "2026-02-02T09:15:00Z"),
            ],
            {
                "C1": met("Coverage/d01-cov"),
                "C2": met("Condition/d01-osa"),
                "C3": met("Observation/d01-ahi", 31.5),
                "C4": met("Encounter/d01-visit", "2026-02-02"),
                "C5": met("Patient/d01-pat"),
                "C6": C6,
            },
        )
    )

    p = "d02-pat"
    out.append(
        (
            "D02",
            "2026-03-20",
            "Several qualifying results and visits: the most recent supplies the answer.",
            [
                patient(p, "1960-01-01"),
                coverage("d02-cov", p, "active", "SHP"),
                condition("d02-osa", p, ICD10, "G47.33", "active", "confirmed"),
                observation("d02-ahi-old", p, "final", "90563-8", 20, when="2025-05-01"),
                observation("d02-ahi-new", p, "final", "90563-8", 35, when="2026-01-10"),
                encounter("d02-visit-old", p, "finished", "AMB", "2025-10-01"),
                encounter("d02-visit-new", p, "finished", "AMB", "2026-03-01"),
            ],
            {
                "C1": met("Coverage/d02-cov"),
                "C2": met("Condition/d02-osa"),
                "C3": met(["Observation/d02-ahi-new", "Observation/d02-ahi-old"], 35),
                "C4": met(["Encounter/d02-visit-new", "Encounter/d02-visit-old"], "2026-03-01"),
                "C5": met("Patient/d02-pat"),
                "C6": C6,
            },
        )
    )

    p = "d03-pat"
    out.append(
        (
            "D03",
            "2026-01-31",
            "Draft coverage; specific plus unspecified diagnosis (Met); same-date tie goes to "
            "the lowest id; no visits; 18th birthday is tomorrow.",
            [
                patient(p, "2008-02-01"),
                coverage("d03-cov", p, "draft", "SHP"),
                condition("d03-osa", p, ICD10, "G47.33", "active", "confirmed"),
                condition("d03-sa", p, ICD10, "G47.30", "active", "confirmed"),
                observation("d03-ahi-b", p, "final", "90563-8", 18, when="2025-12-01"),
                observation("d03-ahi-a", p, "final", "90563-8", 22, when="2025-12-01"),
            ],
            {
                "C1": item("not_met", "COVERAGE_NOT_ACTIVE", ["Coverage/d03-cov"], False),
                "C2": met("Condition/d03-osa"),
                "C3": met(["Observation/d03-ahi-a", "Observation/d03-ahi-b"], 22),
                "C4": MISSING,
                "C5": item("not_met", "UNDER_18", ["Patient/d03-pat"], False),
                "C6": C6,
            },
        )
    )

    p = "d04-pat"
    d04_cov = coverage("d04-cov", p, "active", "OTHER")
    d04_cov["payor"].append({"identifier": {"system": PAYER_ID, "value": "SHP"}})
    out.append(
        (
            "D04",
            "2026-08-31",
            "Coverage listing two payors including SHP; resolved diagnosis only; stale "
            "qualifying AHI does not rescue an in-window low one; future and cancelled "
            "visits ignored; birthday on the as-of date.",
            [
                patient(p, "1970-08-31"),
                d04_cov,
                condition("d04-osa", p, ICD10, "G47.33", "resolved", "confirmed"),
                observation("d04-ahi-stale", p, "final", "90563-8", 40, when="2025-08-30"),
                observation("d04-ahi-low", p, "final", "90563-8", 10, when="2026-05-05"),
                encounter("d04-visit-future", p, "finished", "AMB", "2026-09-15"),
                encounter("d04-visit-cancelled", p, "cancelled", "AMB", "2026-07-01"),
            ],
            {
                "C1": met("Coverage/d04-cov"),
                "C2": item(
                    "not_met",
                    "DIAGNOSIS_NOT_ACTIVE_OR_UNCONFIRMED",
                    ["Condition/d04-osa"],
                    False,
                ),
                "C3": item("not_met", "VALUE_BELOW_THRESHOLD", ["Observation/d04-ahi-low"], 10),
                "C4": MISSING,
                "C5": met("Patient/d04-pat"),
                "C6": C6,
            },
        )
    )

    p = "d05-pat"
    out.append(
        (
            "D05",
            "2026-04-30",
            "Coverage starts the day after as-of; local OSA code plus a diagnosis without "
            "clinical status (first review reason wins); local AHI code only; visit without "
            "a class; year-month birth date.",
            [
                patient(p, "1975-06"),
                coverage("d05-cov", p, "active", "SHP", "2026-05-01"),
                condition("d05-osa-local", p, LOCAL, "OSA", "active", "confirmed"),
                condition("d05-osa", p, ICD10, "G47.33", None, "confirmed"),
                observation("d05-ahi", p, "final", "AHI", 25, when="2026-03-15", system=LOCAL),
                without(encounter("d05-visit", p, "finished", "AMB", "2026-03-20"), "class"),
            ],
            {
                "C1": item("not_met", "COVERAGE_NOT_ACTIVE", ["Coverage/d05-cov"], False),
                "C2": item(
                    "needs_review",
                    "UNEXPECTED_CODE_SYSTEM",
                    ["Condition/d05-osa", "Condition/d05-osa-local"],
                ),
                "C3": item("needs_review", "UNEXPECTED_CODE_SYSTEM", ["Observation/d05-ahi"]),
                "C4": item("not_met", "NOT_AMBULATORY", ["Encounter/d05-visit"]),
                "C5": item("needs_review", "IMPRECISE_DATE", ["Patient/d05-pat"]),
                "C6": C6,
            },
        )
    )

    p = "d06-pat"
    out.append(
        (
            "D06",
            "2026-04-30",
            "Only coverage is entered in error; AHI without a value next to a qualifying one "
            "(review wins); virtual and in-person visits (Met); invalid calendar birth date.",
            [
                patient(p, "1988-02-30"),
                coverage("d06-cov", p, "entered-in-error", "SHP"),
                condition("d06-osa", p, ICD10, "G47.33", "active", "confirmed"),
                observation("d06-ahi-novalue", p, "final", "90563-8", None, when="2026-03-01"),
                observation(
                    "d06-ahi", p, "final", "90563-8", 19, unit_code="{events}/h", when="2026-03-02"
                ),
                encounter("d06-visit-vr", p, "finished", "VR", "2026-03-10"),
                encounter("d06-visit-amb", p, "finished", "AMB", "2026-03-05"),
            ],
            {
                "C1": MISSING,
                "C2": met("Condition/d06-osa"),
                "C3": item("needs_review", "VALUE_ABSENT", ["Observation/d06-ahi-novalue"]),
                "C4": met("Encounter/d06-visit-amb", "2026-03-05"),
                "C5": item("needs_review", "IMPRECISE_DATE", ["Patient/d06-pat"]),
                "C6": C6,
            },
        )
    )

    p = "d07-pat"
    out.append(
        (
            "D07",
            "2026-06-30",
            "Coverage ended the day before; provisional and inactive diagnosis; AHI with a "
            "year-month date (unsupported); visit with a year-month start (ignored).",
            [
                patient(p, "1950-12-31"),
                coverage("d07-cov", p, "active", "SHP", "2025-07-01", "2026-06-29"),
                condition("d07-osa", p, ICD10, "G47.33", "inactive", "provisional"),
                observation("d07-ahi", p, "final", "90563-8", 30, when="2026-05"),
                encounter("d07-visit", p, "finished", "AMB", "2026-06"),
            ],
            {
                "C1": item("not_met", "COVERAGE_NOT_ACTIVE", ["Coverage/d07-cov"], False),
                "C2": item(
                    "not_met",
                    "DIAGNOSIS_NOT_ACTIVE_OR_UNCONFIRMED",
                    ["Condition/d07-osa"],
                    False,
                ),
                "C3": item("needs_review", "DATE_UNSUPPORTED", ["Observation/d07-ahi"]),
                "C4": MISSING,
                "C5": met("Patient/d07-pat"),
                "C6": C6,
            },
        )
    )

    p = "d08-pat"
    out.append(
        (
            "D08",
            "2026-06-30",
            "Coverage without a status; refuted diagnosis; AHI 14.99 (below); cancelled and "
            "future results ignored; visit exactly 180 days before (in window).",
            [
                patient(p, "1966-04-04"),
                without(coverage("d08-cov", p, "active", "SHP"), "status"),
                condition("d08-osa", p, ICD10, "G47.33", "active", "refuted"),
                observation("d08-ahi", p, "final", "90563-8", 14.99, when="2026-02-01"),
                observation("d08-ahi-cancelled", p, "cancelled", "90563-8", 50, when="2026-03-01"),
                observation("d08-ahi-future", p, "final", "90563-8", 40, when="2026-07-15"),
                encounter("d08-visit", p, "finished", "AMB", "2026-01-01"),
            ],
            {
                "C1": item("not_met", "COVERAGE_NOT_ACTIVE", ["Coverage/d08-cov"], False),
                "C2": item(
                    "not_met",
                    "DIAGNOSIS_NOT_ACTIVE_OR_UNCONFIRMED",
                    ["Condition/d08-osa"],
                    False,
                ),
                "C3": item("not_met", "VALUE_BELOW_THRESHOLD", ["Observation/d08-ahi"], 14.99),
                "C4": met("Encounter/d08-visit", "2026-01-01"),
                "C5": met("Patient/d08-pat"),
                "C6": C6,
            },
        )
    )

    p = "d09-pat"
    out.append(
        (
            "D09",
            "2026-06-30",
            "Corrected AHI of exactly 15.0 in {events}/h; a stale preliminary result is set "
            "aside; entered-in-error OSA ignored, unspecified apnea remains; only stale visits.",
            [
                patient(p, "1972-09-09"),
                coverage("d09-cov", p, "active", "SHP", "2026-01-01"),
                condition("d09-osa-err", p, ICD10, "G47.33", "active", "entered-in-error"),
                condition("d09-sa", p, ICD10, "G47.30", "active", "confirmed"),
                observation(
                    "d09-ahi",
                    p,
                    "corrected",
                    "90563-8",
                    15.0,
                    unit_code="{events}/h",
                    when="2026-04-04",
                ),
                observation("d09-ahi-prelim", p, "preliminary", "90563-8", 22, when="2025-06-01"),
                encounter("d09-visit-amb", p, "finished", "AMB", "2025-12-31"),
                encounter("d09-visit-ed", p, "finished", "EMER", "2025-11-30"),
            ],
            {
                "C1": met("Coverage/d09-cov"),
                "C2": item("not_met", "DIAGNOSIS_NOT_SPECIFIC", ["Condition/d09-sa"], False),
                "C3": met("Observation/d09-ahi", 15),
                "C4": item(
                    "needs_review",
                    "OUTSIDE_LOOKBACK",
                    ["Encounter/d09-visit-amb", "Encounter/d09-visit-ed"],
                ),
                "C5": met("Patient/d09-pat"),
                "C6": C6,
            },
        )
    )

    p = "d10-pat"
    out.append(
        (
            "D10",
            "2026-06-30",
            "Three review reasons on three results plus one qualifying result: review wins, "
            "and the reason is the first in the rule's order (preliminary).",
            [
                patient(p, "1979-03-03"),
                coverage("d10-cov", p, "active", "SHP"),
                condition("d10-osa", p, ICD10, "G47.33", "active", "confirmed"),
                observation(
                    "d10-ahi-unit", p, "final", "90563-8", 20, unit_code="/min", when="2026-05-01"
                ),
                observation(
                    "d10-ahi-cmp", p, "final", "90563-8", 25, comparator=">=", when="2026-05-02"
                ),
                observation("d10-ahi-prelim", p, "preliminary", "90563-8", 30, when="2026-05-03"),
                observation("d10-ahi-ok", p, "final", "90563-8", 30, when="2026-05-04"),
                encounter("d10-visit", p, "finished", "AMB", "2026-05-10"),
            ],
            {
                "C1": met("Coverage/d10-cov"),
                "C2": met("Condition/d10-osa"),
                "C3": item(
                    "needs_review",
                    "PRELIMINARY_RESULT",
                    [
                        "Observation/d10-ahi-cmp",
                        "Observation/d10-ahi-prelim",
                        "Observation/d10-ahi-unit",
                    ],
                ),
                "C4": met("Encounter/d10-visit", "2026-05-10"),
                "C5": met("Patient/d10-pat"),
                "C6": C6,
            },
        )
    )

    p = "d11-pat"
    out.append(
        (
            "D11",
            "2026-06-30",
            "Other payer active and SHP draft; no diagnosis; AHI 15 and 14.9 in window "
            "(conflict); no visits; patient without a birth date.",
            [
                patient(p, None),
                coverage("d11-cov-other", p, "active", "OTHER"),
                coverage("d11-cov-shp", p, "draft", "SHP"),
                observation("d11-ahi-a", p, "final", "90563-8", 15, when="2026-01-15"),
                observation("d11-ahi-b", p, "final", "90563-8", 14.9, when="2026-02-15"),
            ],
            {
                "C1": item("not_met", "COVERAGE_NOT_ACTIVE", ["Coverage/d11-cov-shp"], False),
                "C2": MISSING,
                "C3": item(
                    "needs_review",
                    "CONFLICTING_VALUES",
                    ["Observation/d11-ahi-a", "Observation/d11-ahi-b"],
                ),
                "C4": MISSING,
                "C5": MISSING,
                "C6": C6,
            },
        )
    )

    p = "d12-pat"
    d12_ahi = observation("d12-ahi", p, "final", "90563-8", 17, when="2026-03-03")
    d12_ahi["code"]["coding"].append({"system": LOINC, "code": "69990-0"})
    d12_visit = encounter("d12-visit", p, "finished", "AMB", "2026-04-04")
    d12_visit["class"]["system"] = "urn:example:other-class-system"
    out.append(
        (
            "D12",
            "2026-06-30",
            "No Patient resource; one result carrying both the diagnostic and the device "
            "code (relevant); AMB code from the wrong system (not ambulatory).",
            [
                coverage("d12-cov", p, "active", "SHP"),
                condition("d12-osa", p, ICD10, "G47.33", "active", "confirmed"),
                d12_ahi,
                d12_visit,
            ],
            {
                "C1": met("Coverage/d12-cov"),
                "C2": met("Condition/d12-osa"),
                "C3": met("Observation/d12-ahi", 17),
                "C4": item("not_met", "NOT_AMBULATORY", ["Encounter/d12-visit"]),
                "C5": MISSING,
                "C6": C6,
            },
        )
    )

    out.append(
        (
            "D13",
            "2026-06-30",
            "Empty bundle: everything Missing except the attestation.",
            [],
            {"C1": MISSING, "C2": MISSING, "C3": MISSING, "C4": MISSING, "C5": MISSING, "C6": C6},
        )
    )

    p = "d14-pat"
    out.append(
        (
            "D14",
            "2024-03-01",
            "Leap year: coverage starts on as-of; only AHI is 366 days old; visit exactly "
            "180 days before; 18th birthday was the day before.",
            [
                patient(p, "2006-02-28"),
                coverage("d14-cov", p, "active", "SHP", "2024-03-01"),
                condition("d14-osa", p, ICD10, "G47.33", "active", "confirmed"),
                observation("d14-ahi", p, "final", "90563-8", 33, when="2023-03-01"),
                encounter("d14-visit", p, "finished", "AMB", "2023-09-03"),
            ],
            {
                "C1": met("Coverage/d14-cov"),
                "C2": met("Condition/d14-osa"),
                "C3": item("needs_review", "OUTSIDE_LOOKBACK", ["Observation/d14-ahi"]),
                "C4": met("Encounter/d14-visit", "2023-09-03"),
                "C5": met("Patient/d14-pat"),
                "C6": C6,
            },
        )
    )

    p = "d15-pat"
    out.append(
        (
            "D15",
            "2026-06-30",
            "Date part used as written: a visit late on the as-of date in a +14:00 zone "
            "counts; a result dated the day after in a -12:00 zone is ignored.",
            [
                patient(p, "1983-10-10"),
                coverage("d15-cov", p, "active", "SHP"),
                condition("d15-osa", p, ICD10, "G47.33", "active", "confirmed"),
                observation("d15-ahi", p, "final", "90563-8", 26, when="2026-07-01T00:30:00-12:00"),
                encounter("d15-visit", p, "finished", "AMB", "2026-06-30T23:59:00+14:00"),
            ],
            {
                "C1": met("Coverage/d15-cov"),
                "C2": met("Condition/d15-osa"),
                "C3": MISSING,
                "C4": met("Encounter/d15-visit", "2026-06-30"),
                "C5": met("Patient/d15-pat"),
                "C6": C6,
            },
        )
    )

    p = "d16-pat"
    d16_cov = coverage("d16-cov", p, "active", "SHP")
    d16_cov["payor"][0]["identifier"]["system"] = "urn:example:another-payer-registry"
    out.append(
        (
            "D16",
            "2026-06-30",
            "Look-alikes that are not relevant: SHP value under another identifier system, "
            "G47.33 under the wrong code system, a registered result, an in-progress visit.",
            [
                patient(p, "1990-01-15"),
                d16_cov,
                condition("d16-osa", p, "http://snomed.info/sct", "G47.33", "active", "confirmed"),
                observation("d16-ahi", p, "registered", "90563-8", 30, when="2026-05-01"),
                encounter("d16-visit", p, "in-progress", "AMB", "2026-06-01"),
            ],
            {
                "C1": MISSING,
                "C2": MISSING,
                "C3": MISSING,
                "C4": MISSING,
                "C5": met("Patient/d16-pat"),
                "C6": C6,
            },
        )
    )

    p = "d17-pat"
    out.append(
        (
            "D17",
            "2026-06-30",
            "Coverage end written as a year only (not a full date, D-004); two low results "
            "(answer is the most recent); two virtual visits; unspecified apnea only.",
            [
                patient(p, "1969-07-20"),
                coverage("d17-cov", p, "active", "SHP", "2025-01-01", "2026"),
                condition("d17-sa", p, ICD10, "G47.30", "active", "confirmed"),
                observation("d17-ahi-a", p, "final", "90563-8", 9, when="2026-01-01"),
                observation("d17-ahi-b", p, "final", "90563-8", 12, when="2026-05-01"),
                encounter("d17-visit-a", p, "finished", "VR", "2026-02-01"),
                encounter("d17-visit-b", p, "finished", "VR", "2026-06-01"),
            ],
            {
                "C1": item("not_met", "COVERAGE_NOT_ACTIVE", ["Coverage/d17-cov"], False),
                "C2": item("not_met", "DIAGNOSIS_NOT_SPECIFIC", ["Condition/d17-sa"], False),
                "C3": item(
                    "not_met",
                    "VALUE_BELOW_THRESHOLD",
                    ["Observation/d17-ahi-a", "Observation/d17-ahi-b"],
                    12,
                ),
                "C4": item(
                    "not_met",
                    "NOT_AMBULATORY",
                    ["Encounter/d17-visit-a", "Encounter/d17-visit-b"],
                ),
                "C5": met("Patient/d17-pat"),
                "C6": C6,
            },
        )
    )

    p = "d18-pat"
    out.append(
        (
            "D18",
            "2026-06-30",
            "A qualifying diagnosis next to a local-code diagnosis: any review resource "
            "wins, so Needs review (conservative by design).",
            [
                patient(p, "1977-12-12"),
                coverage("d18-cov", p, "active", "SHP"),
                condition("d18-osa", p, ICD10, "G47.33", "active", "confirmed"),
                condition("d18-osa-local", p, LOCAL, "OSA", "active", "confirmed"),
                observation("d18-ahi", p, "final", "90563-8", 21, when="2026-04-01"),
                observation("d18-ahi-stale", p, "final", "90563-8", 5, when="2024-04-01"),
                encounter("d18-visit", p, "finished", "AMB", "2026-06-15"),
            ],
            {
                "C1": met("Coverage/d18-cov"),
                "C2": item("needs_review", "UNEXPECTED_CODE_SYSTEM", ["Condition/d18-osa-local"]),
                "C3": met("Observation/d18-ahi", 21),
                "C4": met("Encounter/d18-visit", "2026-06-15"),
                "C5": met("Patient/d18-pat"),
                "C6": C6,
            },
        )
    )

    p = "d19-pat"
    out.append(
        (
            "D19",
            "2026-06-30",
            "An ended SHP coverage next to a current one (Met); comparator only; newer "
            "virtual visit does not block an in-person one; 18th birthday on as-of.",
            [
                patient(p, "2008-06-30"),
                coverage("d19-cov-old", p, "active", "SHP", "2024-01-01", "2024-12-31"),
                coverage("d19-cov-new", p, "active", "SHP", "2025-01-01"),
                condition("d19-osa", p, ICD10, "G47.33", "active", "confirmed"),
                condition("d19-osa-diff", p, ICD10, "G47.33", "active", "differential"),
                observation(
                    "d19-ahi", p, "final", "90563-8", 40, comparator=">", when="2026-03-03"
                ),
                encounter("d19-visit-amb", p, "finished", "AMB", "2026-05-01"),
                encounter("d19-visit-vr", p, "finished", "VR", "2026-06-01"),
            ],
            {
                "C1": met("Coverage/d19-cov-new"),
                "C2": met("Condition/d19-osa"),
                "C3": item("needs_review", "VALUE_HAS_COMPARATOR", ["Observation/d19-ahi"]),
                "C4": met("Encounter/d19-visit-amb", "2026-05-01"),
                "C5": met("Patient/d19-pat"),
                "C6": C6,
            },
        )
    )

    p = "d20-pat"
    out.append(
        (
            "D20",
            "2026-06-30",
            "Boundaries: AHI exactly 365 days before as-of counts; visit and coverage end on "
            "the as-of date count; patient born that day (age 0).",
            [
                patient(p, "2026-06-30"),
                coverage("d20-cov", p, "active", "SHP", "2026-01-01", "2026-06-30"),
                condition("d20-osa", p, ICD10, "G47.33", "active", "confirmed"),
                observation("d20-ahi", p, "final", "90563-8", 50, when="2025-06-30"),
                encounter("d20-visit", p, "finished", "AMB", "2026-06-30"),
            ],
            {
                "C1": met("Coverage/d20-cov"),
                "C2": met("Condition/d20-osa"),
                "C3": met("Observation/d20-ahi", 50),
                "C4": met("Encounter/d20-visit", "2026-06-30"),
                "C5": item("not_met", "UNDER_18", ["Patient/d20-pat"], False),
                "C6": C6,
            },
        )
    )

    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for case_id, as_of, purpose, resources, expected_items in cases():
        write_json(OUT / f"{case_id}.bundle.json", bundle(case_id, resources))
        expected = {
            "case_id": case_id,
            "as_of": as_of,
            "policy": POLICY,
            "purpose": purpose,
            "items": expected_items,
        }
        write_json(OUT / f"{case_id}.expected.json", expected)
    print(f"Wrote {len(cases()) * 2} files to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
