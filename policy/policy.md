# Synthetic Health Plan: Prior Authorization Documentation Policy
## CPAP device, initial authorization, adults with obstructive sleep apnea

Policy ID: SHP-PA-CPAP-001 · Version: 0.1.1 · Status: synthetic, for demonstration

> SYNTHETIC POLICY. "Synthetic Health Plan" is not a real payer. These criteria were
> invented for a portfolio demonstration of documentation checking. They are
> simplified, are not based on any real payer's policy text, and are not clinical
> guidance or coverage advice.

## 1. Scope
Applies to a request for initial authorization of a CPAP device for an adult with
obstructive sleep apnea. That prior authorization is required for the order is a
given. This policy defines the documentation the record must contain; it does not
define medical necessity, and the checker never predicts an approval decision.

## 2. Definitions
- As-of date: the evaluation date supplied with each run. All windows use it; the
  computer's clock is never used.
- Window of N days: a date d is in the window if (as-of date − N days) ≤ d ≤ as-of
  date, counting calendar days, both ends inclusive. Dates after the as-of date are
  ignored. Only the date part of a dateTime is used, as written (no time-zone
  conversion).
- Payer identifier: system "https://github.com/pushkarc20/pa-requirements-checker/payer-id",
  value "SHP".
- Local code system (non-standard codes that should be reviewed, not trusted):
  "https://github.com/pushkarc20/pa-requirements-checker/local-codes".
- Ignored resources: any resource with status "entered-in-error" (for Condition,
  which has no status element: verificationStatus "entered-in-error"), and any
  resource or status that a criterion lists as ignored. Ignored resources never
  count as evidence of any kind.

## 3. How each criterion gets its status
For each criterion, the checker:
1. Collects the relevant resources (codes listed under that criterion), dropping
   ignored ones. If none remain: Missing (NO_EVIDENCE).
2. For criteria with a window, sets aside resources dated outside it ("stale").
3. Classifies each remaining resource as qualifying, non-qualifying, or
   needs-review (with a reason).
4. Assigns the status, in this order:
   a. Any needs-review resource: Needs review, with the first applicable reason in
      the criterion's reason order.
   b. C3 only: at least one qualifying and at least one non-qualifying resource:
      Needs review (CONFLICTING_VALUES).
   c. Any qualifying resource: Met (MET).
   d. Any non-qualifying resource: Not met, with the first applicable reason in the
      criterion's reason order.
   e. Only stale resources remain: Needs review (OUTSIDE_LOOKBACK).
Evidence listed: the resources used in the deciding step, sorted by resource type
and id: for (a), every needs-review resource whatever its reason; for (b), every
qualifying and non-qualifying resource; for (c), the qualifying resources; for (d),
the non-qualifying resources; for (e), the stale resources. For C5 the evidence is
the Patient. Missing and Attestation required list no evidence. Ambiguity never
resolves to Met.

## 4. Criteria

### C1. Active coverage with Synthetic Health Plan
- Questionnaire item: linkId "C1", boolean: "Does the record show active coverage
  with Synthetic Health Plan on the as-of date?"
- Relevant: Coverage whose payor reference carries the payer identifier above.
  Coverage with other payers is not relevant.
- Qualifies: status "active" and the as-of date is inside Coverage.period (a
  missing start or end means open on that side; a missing period means open).
- Not met: status "cancelled" or "draft", or the as-of date is outside the period
  (COVERAGE_NOT_ACTIVE).
- Needs review: none defined.
- Window: none. Conflict check: no.
- Answer: true when Met, false when Not met.

### C2. Confirmed, active diagnosis of obstructive sleep apnea
- Questionnaire item: linkId "C2", boolean: "Does the record show an active,
  confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33)?"
- Relevant: Condition coded ICD-10-CM (system "http://hl7.org/fhir/sid/icd-10-cm")
  G47.33 or G47.30, or local code "OSA".
- Qualifies: G47.33 with clinicalStatus "active" and verificationStatus "confirmed".
- Not met (reason order): G47.33 with clinicalStatus other than "active", or
  verificationStatus other than "confirmed" (DIAGNOSIS_NOT_ACTIVE_OR_UNCONFIRMED);
  G47.30, sleep apnea unspecified (DIAGNOSIS_NOT_SPECIFIC).
- Needs review (reason order): local code "OSA" (UNEXPECTED_CODE_SYSTEM);
  G47.33 with clinicalStatus or verificationStatus absent (STATUS_ABSENT).
- Window: none. Conflict check: no.
- Answer: true when Met, false when Not met.

### C3. Diagnostic sleep study result within 365 days
- Questionnaire item: linkId "C3", decimal: "Obstructive apnea-hypopnea index from
  the most recent diagnostic sleep study in the past 365 days (events per hour)."
- Relevant: Observation coded LOINC (system "http://loinc.org") 90563-8, or local
  code "AHI". LOINC 69990-0 (24-hour AHI from a positive airway pressure device)
  is not a diagnostic study and is not relevant.
- Ignored: status other than "final", "amended", "corrected" or "preliminary".
- Window: 365 days, using effectiveDateTime.
- Qualifies: value ≥ 15 events per hour.
- Not met: value < 15 (VALUE_BELOW_THRESHOLD).
- Needs review (reason order): local code "AHI" (UNEXPECTED_CODE_SYSTEM); status
  "preliminary" (PRELIMINARY_RESULT); no effectiveDateTime, including an
  effectivePeriod only (DATE_UNSUPPORTED); no valueQuantity value (VALUE_ABSENT);
  valueQuantity has a comparator such as "<" or ">=" (VALUE_HAS_COMPARATOR);
  unit not UCUM (system "http://unitsofmeasure.org") code "/h" or "{events}/h"
  (UNEXPECTED_UNIT).
  DATE_UNSUPPORTED is checked before the window, since the window needs a date.
- Conflict check: yes (step 3.4b).
- Answer: when Met, the value of the most recent qualifying result; when Not met,
  the value of the most recent non-qualifying result. Ties on date: lowest
  resource id.
- Note: the threshold of 15 is a synthetic simplification.

### C4. In-person ambulatory evaluation within 180 days
- Questionnaire item: linkId "C4", date: "Date of the most recent in-person
  ambulatory evaluation in the past 180 days."
- Relevant: Encounter with status "finished".
- Ignored: Encounter with any other status.
- Window: 180 days, using the date part of period.start. An encounter without
  period.start is ignored.
- Qualifies: class code "AMB" (system
  "http://terminology.hl7.org/CodeSystem/v3-ActCode").
- Not met: any other class, including virtual "VR" (NOT_AMBULATORY).
- Needs review: none beyond OUTSIDE_LOOKBACK.
- Conflict check: no.
- Answer: when Met, the date of the most recent qualifying encounter. No answer
  when Not met.

### C5. Adult on the as-of date
- Questionnaire item: linkId "C5", boolean: "Is the patient 18 or older on the
  as-of date?"
- Relevant: Patient.birthDate.
- Qualifies: full date (YYYY-MM-DD) and age on the as-of date is 18 or more
  (birthday counted as reached on the day itself).
- Not met: age under 18 (UNDER_18).
- Needs review: birthDate is year-only or year-month (IMPRECISE_DATE).
- Missing: no birthDate.
- Window: none. Conflict check: no.
- Answer: true when Met, false when Not met.

### C6. Clinician attestation
- Questionnaire item: linkId "C6", boolean: "The ordering clinician attests that
  the patient has received instruction on CPAP use and that a follow-up visit to
  assess benefit is planned."
- Always Attestation required (ATTESTATION_ONLY). Never evaluated against the record
  and never answered automatically.

## 5. Summary
| ID | Requirement | Evidence | Window | Conflict check | Item type |
|----|-------------|----------|--------|----------------|-----------|
| C1 | Active SHP coverage | Coverage | as-of date in period | no | boolean |
| C2 | Active, confirmed OSA diagnosis | Condition | none | no | boolean |
| C3 | Obstructive AHI ≥ 15 from sleep study | Observation | 365 days | yes | decimal |
| C4 | In-person ambulatory evaluation | Encounter | 180 days | no | date |
| C5 | Age 18 or older | Patient | none | no | boolean |
| C6 | Clinician attestation | none | n/a | n/a | boolean (manual) |

## 6. Reason codes
MET · NO_EVIDENCE · ATTESTATION_ONLY · COVERAGE_NOT_ACTIVE ·
DIAGNOSIS_NOT_ACTIVE_OR_UNCONFIRMED · DIAGNOSIS_NOT_SPECIFIC · UNEXPECTED_CODE_SYSTEM ·
STATUS_ABSENT · VALUE_BELOW_THRESHOLD · CONFLICTING_VALUES · PRELIMINARY_RESULT ·
DATE_UNSUPPORTED · VALUE_ABSENT · VALUE_HAS_COMPARATOR · UNEXPECTED_UNIT ·
OUTSIDE_LOOKBACK · NOT_AMBULATORY · UNDER_18 · IMPRECISE_DATE

## 7. Codes used (checked 2026-11-27)
- ICD-10-CM G47.33, obstructive sleep apnea (adult) (pediatric); G47.30, sleep
  apnea, unspecified. Confirmed valid for FY 2026; FY 2027 (effective
  October 1, 2026) not yet checked.
- LOINC 90563-8, obstructive apnea hypopnea index (polysomnography panel member).
- LOINC 69990-0, apnea hypopnea index 24 hour (positive airway pressure panel):
  named only to exclude it.
- HL7 v3 ActCode AMB (ambulatory), VR (virtual).
- UCUM "/h", "{events}/h".
