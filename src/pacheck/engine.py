"""Rules engine: one status, reason, evidence list and answer per questionnaire item.

Implements policy/policy.md section 3 exactly. Every resource relevant to an item
is classified as qualifying, non-qualifying, needs-review (with a reason) or stale;
the item status then follows the fixed order (a) to (e). Ambiguity never resolves
to Met. The as-of date is always passed in; the computer's clock is never read.

Interpretations the policy leaves open are listed in docs/DECISIONS.md (D-004).
"""

import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from pacheck.models import ParsedRecord
from pacheck.rules import Policy

MET, NOT_MET, MISSING = "met", "not_met", "missing"
NEEDS_REVIEW, ATTESTATION = "needs_review", "attestation_required"

_FULL_DATE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})")

Answer = bool | Decimal | str | None


class ItemResult(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    link_id: str
    status: str
    reason: str
    evidence: tuple[str, ...] = ()
    answer: Answer = None


class EvaluationResult(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    as_of: date
    policy_id: str
    policy_version: str
    questionnaire_url: str
    questionnaire_version: str
    items: tuple[ItemResult, ...]


# ---------- dates ----------


def date_part(value: str | None) -> date | None:
    """The calendar date written at the start of a FHIR date or dateTime, if complete."""
    if value is None:
        return None
    match = _FULL_DATE.match(value)
    if not match:
        return None
    try:
        return date(int(match[1]), int(match[2]), int(match[3]))
    except ValueError:
        return None


def window_start(as_of: date, days: int) -> date:
    return as_of - timedelta(days=days)


# ---------- classification bookkeeping ----------


@dataclass
class _Sorted:
    """Relevant resources sorted into the buckets used by policy section 3."""

    qualifying: list[tuple[str, date | None, Answer]] = field(default_factory=list)
    non_qualifying: list[tuple[str, str, date | None, Answer]] = field(default_factory=list)
    review: list[tuple[str, str]] = field(default_factory=list)  # (ref, reason)
    stale: list[str] = field(default_factory=list)

    def empty(self) -> bool:
        return not (self.qualifying or self.non_qualifying or self.review or self.stale)


def _first(reasons: set[str], order: list[str]) -> str:
    for reason in order:
        if reason in reasons:
            return reason
    raise AssertionError(f"reason not in the rule's order: {sorted(reasons)}")


def _most_recent(entries: list, date_index: int, answer_index: int) -> Answer:
    """Answer of the most recent entry; ties on date go to the lowest resource id."""
    ordered = sorted(entries, key=lambda e: (-(e[date_index] or date.min).toordinal(), e[0]))
    return ordered[0][answer_index]


def _decide(link_id: str, rule: dict, buckets: _Sorted, answer_type: str) -> ItemResult:
    """Policy section 3, step 4 (a) to (e)."""
    if buckets.empty():
        return ItemResult(link_id=link_id, status=MISSING, reason="NO_EVIDENCE")
    if buckets.review:
        reason = _first({r for _, r in buckets.review}, rule["review_reason_order"])
        refs = tuple(sorted(ref for ref, _ in buckets.review))
        return ItemResult(link_id=link_id, status=NEEDS_REVIEW, reason=reason, evidence=refs)
    if rule["conflict_check"] and buckets.qualifying and buckets.non_qualifying:
        refs = [q[0] for q in buckets.qualifying] + [n[0] for n in buckets.non_qualifying]
        return ItemResult(
            link_id=link_id,
            status=NEEDS_REVIEW,
            reason="CONFLICTING_VALUES",
            evidence=tuple(sorted(refs)),
        )
    if buckets.qualifying:
        answer = True if answer_type == "boolean" else _most_recent(buckets.qualifying, 1, 2)
        refs = tuple(sorted(q[0] for q in buckets.qualifying))
        return ItemResult(link_id=link_id, status=MET, reason="MET", evidence=refs, answer=answer)
    if buckets.non_qualifying:
        reason = _first({n[1] for n in buckets.non_qualifying}, rule["not_met_reason_order"])
        if answer_type == "boolean":
            answer: Answer = False
        elif answer_type == "decimal":
            answer = _most_recent(buckets.non_qualifying, 2, 3)
        else:
            answer = None  # a date item has no derivable answer when Not met
        refs = tuple(sorted(n[0] for n in buckets.non_qualifying))
        return ItemResult(
            link_id=link_id, status=NOT_MET, reason=reason, evidence=refs, answer=answer
        )
    refs = tuple(sorted(buckets.stale))
    return ItemResult(
        link_id=link_id, status=NEEDS_REVIEW, reason="OUTSIDE_LOOKBACK", evidence=refs
    )


# ---------- per-kind classifiers ----------


def _coverage(record: ParsedRecord, rule: dict, policy: Policy, as_of: date) -> _Sorted:
    payer = (policy.system(rule["payer_identifier"]["system"]), rule["payer_identifier"]["value"])
    buckets = _Sorted()
    for cov in record.coverages:
        if cov.status in policy.ignored_statuses:
            continue
        if payer not in {(p.system, p.code) for p in cov.payor_identifiers}:
            continue
        ref = f"Coverage/{cov.id}"
        start, end = date_part(cov.period_start), date_part(cov.period_end)
        start_ok = cov.period_start is None or (start is not None and start <= as_of)
        end_ok = cov.period_end is None or (end is not None and as_of <= end)
        if cov.status in rule["qualifying_statuses"] and start_ok and end_ok:
            buckets.qualifying.append((ref, None, True))
        else:
            buckets.non_qualifying.append((ref, "COVERAGE_NOT_ACTIVE", None, False))
    return buckets


def _condition(record: ParsedRecord, rule: dict, policy: Policy, as_of: date) -> _Sorted:
    qualifying = policy.codes(rule, "qualifying_codes")
    not_specific = policy.codes(rule, "not_specific_codes")
    nonstandard = policy.codes(rule, "nonstandard_codes")
    buckets = _Sorted()
    for cond in record.conditions:
        if cond.verification_status in policy.ignored_statuses:
            continue  # D-003: Condition records entered-in-error in verificationStatus
        codes = {(c.system, c.code) for c in cond.codings}
        ref = f"Condition/{cond.id}"
        if codes & qualifying:
            if cond.clinical_status is None or cond.verification_status is None:
                buckets.review.append((ref, "STATUS_ABSENT"))
            elif (
                cond.clinical_status == rule["required_clinical_status"]
                and cond.verification_status == rule["required_verification_status"]
            ):
                buckets.qualifying.append((ref, None, True))
            else:
                buckets.non_qualifying.append(
                    (ref, "DIAGNOSIS_NOT_ACTIVE_OR_UNCONFIRMED", None, False)
                )
        elif codes & not_specific:
            buckets.non_qualifying.append((ref, "DIAGNOSIS_NOT_SPECIFIC", None, False))
        elif codes & nonstandard:
            buckets.review.append((ref, "UNEXPECTED_CODE_SYSTEM"))
    return buckets


def _observation_quantity(record: ParsedRecord, rule: dict, policy: Policy, as_of: date) -> _Sorted:
    qualifying_codes = policy.codes(rule, "qualifying_codes")
    nonstandard = policy.codes(rule, "nonstandard_codes")
    units = policy.codes(rule, "accepted_units")
    eligible = set(rule["eligible_statuses"])
    preliminary = set(rule["preliminary_statuses"])
    start = window_start(as_of, rule["lookback_days"])
    threshold = Decimal(str(rule["threshold"]["value"]))
    order = rule["review_reason_order"]
    buckets = _Sorted()
    for obs in record.observations:
        codes = {(c.system, c.code) for c in obs.codings}
        standard = bool(codes & qualifying_codes)
        if not standard and not codes & nonstandard:
            continue  # not relevant (e.g. LOINC 69990-0, device data)
        if obs.status in policy.ignored_statuses or obs.status not in eligible | preliminary:
            continue
        ref = f"Observation/{obs.id}"
        when = date_part(obs.effective_date_time)
        if when is not None and when > as_of:
            continue  # dates after the as-of date are ignored
        if when is not None and when < start:
            buckets.stale.append(ref)
            continue
        reasons = set()
        if not standard:
            reasons.add("UNEXPECTED_CODE_SYSTEM")
        if obs.status in preliminary:
            reasons.add("PRELIMINARY_RESULT")
        if when is None:
            reasons.add("DATE_UNSUPPORTED")  # checked before the window (policy C3)
        if obs.value is None:
            reasons.add("VALUE_ABSENT")
        if obs.value_comparator is not None:
            reasons.add("VALUE_HAS_COMPARATOR")
        if obs.unit is None or (obs.unit.system, obs.unit.code) not in units:
            reasons.add("UNEXPECTED_UNIT")
        if reasons:
            buckets.review.append((ref, _first(reasons, order)))
        elif obs.value >= threshold:
            buckets.qualifying.append((ref, when, obs.value))
        else:
            buckets.non_qualifying.append((ref, "VALUE_BELOW_THRESHOLD", when, obs.value))
    return buckets


def _encounter(record: ParsedRecord, rule: dict, policy: Policy, as_of: date) -> _Sorted:
    eligible = set(rule["eligible_statuses"])
    qualifying_class = (
        policy.system(rule["qualifying_class"]["system"]),
        rule["qualifying_class"]["code"],
    )
    start = window_start(as_of, rule["lookback_days"])
    buckets = _Sorted()
    for enc in record.encounters:
        if enc.status not in eligible:
            continue
        when = date_part(enc.period_start)
        if when is None or when > as_of:
            continue  # no usable start date, or after the as-of date
        ref = f"Encounter/{enc.id}"
        if when < start:
            buckets.stale.append(ref)
            continue
        cls = enc.encounter_class
        if cls is not None and (cls.system, cls.code) == qualifying_class:
            buckets.qualifying.append((ref, when, when.isoformat()))
        else:
            buckets.non_qualifying.append((ref, "NOT_AMBULATORY", when, None))
    return buckets


def _patient_age(record: ParsedRecord, rule: dict, policy: Policy, as_of: date) -> _Sorted:
    buckets = _Sorted()
    patient = record.patient
    if patient is None or patient.birth_date is None:
        return buckets
    ref = f"Patient/{patient.id}"
    born = date_part(patient.birth_date)
    if born is None or len(patient.birth_date) != 10:
        # year-only, year-month, or not a valid calendar date
        buckets.review.append((ref, "IMPRECISE_DATE"))
        return buckets
    age = as_of.year - born.year - ((as_of.month, as_of.day) < (born.month, born.day))
    if age >= rule["min_age_years"]:
        buckets.qualifying.append((ref, None, True))
    else:
        buckets.non_qualifying.append((ref, "UNDER_18", None, False))
    return buckets


CLASSIFIERS = {
    "coverage": _coverage,
    "condition": _condition,
    "observation_quantity": _observation_quantity,
    "encounter": _encounter,
    "patient_age": _patient_age,
}


# ---------- entry point ----------


def evaluate(record: ParsedRecord, policy: Policy, as_of: date) -> EvaluationResult:
    """Evaluate every questionnaire item for one patient on the given as-of date."""
    if isinstance(as_of, datetime) or not isinstance(as_of, date):
        raise TypeError("as_of must be a datetime.date (a calendar date, not a timestamp)")
    results = []
    for link_id, rule in policy.items.items():
        if rule["kind"] == "attestation":
            results.append(
                ItemResult(link_id=link_id, status=ATTESTATION, reason="ATTESTATION_ONLY")
            )
            continue
        buckets = CLASSIFIERS[rule["kind"]](record, rule, policy, as_of)
        results.append(_decide(link_id, rule, buckets, rule["answer_type"]))
    return EvaluationResult(
        as_of=as_of,
        policy_id=policy.policy_id,
        policy_version=policy.policy_version,
        questionnaire_url=policy.questionnaire_url,
        questionnaire_version=policy.questionnaire_version,
        items=tuple(results),
    )
