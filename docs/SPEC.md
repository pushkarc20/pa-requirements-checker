# Specification: Prior Authorization Documentation Requirements Checker

Version: 0.2 · Date: 2026-11-27 (v0.1 approved; v0.2 adds D-002 refinements)
Related: docs/PLAN.md (scope), docs/DECISIONS.md, docs/standards-notes.md (sources)

## 1. Purpose
Before a prior authorization request is submitted, show a coordinator which of a
payer's documentation requirements the structured patient record already satisfies,
which are missing, and which need a human, with the evidence for each. The workflow
is modeled on HL7 Da Vinci DTR (payer Questionnaire pre-populated from the record,
then reviewed by a person). It is a portfolio demonstration, not a conformant DTR
implementation, and it uses synthetic data only.

## 2. User and job to be done
- User: prior authorization coordinator at an outpatient practice.
- Job: "Before I submit, tell me what the record already shows for each payer
  requirement, what is missing, and what I must confirm myself, so I can fix gaps
  before the payer pends or denies the request."
- Not the user: clinicians making care decisions; payer reviewers.

## 3. Scope
In scope: one synthetic payer ("Synthetic Health Plan"), one service (initial
authorization of CPAP for obstructive sleep apnea), one Questionnaire, structured
FHIR data only. Out of scope: everything on the PLAN.md cut list. Prior authorization
being required for the order is a fixed input.

## 4. Inputs
### 4.1 Patient record
- One FHIR R4 (4.0.1) Bundle in JSON, type "collection", shaped to US Core 6.1.0.
- Required synthetic tag on Bundle.meta.tag:
  system "https://github.com/pushkarc20/pa-requirements-checker/data-origin",
  code "synthetic". Bundles without it are rejected before any processing.
- Resource types read: Patient (birth date only), Coverage, Condition, Observation,
  Encounter, Procedure. All other resource types are ignored.
- Fields read are an explicit allow-list (finalized in Step 4). Never read: narrative
  (text), note fields, any Annotation, names, addresses, telecom, identifiers.
  DocumentReference and other document-bearing resources are ignored.
### 4.2 Policy package (synthetic, in policy/)
- policy.md: human-readable policy with numbered criteria.
- questionnaire.json: FHIR R4 Questionnaire; one item per criterion (linkId).
- rules.yaml: one deterministic rule per linkId: concept codes (code system + code),
  value constraints (comparator, threshold, unit), lookback window in days, and
  whether the item is attestation-only.
### 4.3 Run parameters
- as_of: explicit evaluation date (ISO 8601). All lookback windows are computed from
  it; the system clock is never used.

## 5. Processing
1. Validate the Bundle (JSON, Bundle type, synthetic tag). Reject on failure with
   a clear error; produce no partial output.
2. Parse through the allow-list into internal models.
3. For each Questionnaire item, apply its rule and assign exactly one status (6).
4. Build outputs (7, 8). The same inputs always produce byte-identical JSON outputs.

## 6. Item statuses and precedence
Definitions, applied per item using only resources relevant to that item's concept:
- Attestation required: the rule marks the item attestation-only. It is never
  evaluated against the record and never answered automatically.
- Needs review: any relevant evidence is ambiguous: unexpected unit (no unit
  conversion in MVP); a code from a declared non-standard code system for the
  concept (listed per item in rules.yaml); relevant evidence exists only outside
  the lookback window; or, for items whose rule enables the conflict check,
  in-window evidence conflicts (at least one qualifying and at least one
  non-qualifying value). Item-specific review reasons are defined in
  policy/policy.md (D-002).
- Met: at least one qualifying in-window resource and no condition for Needs review.
- Not met: relevant in-window evidence exists and none of it qualifies.
- Missing: no relevant evidence at all.
Precedence when evaluating: Attestation required, then Needs review, then Met, then
Not met, then Missing. Safety principle: ambiguity never resolves to Met.
Every status carries a reason code (e.g. MET_IN_WINDOW, NO_EVIDENCE,
VALUE_BELOW_THRESHOLD, OUTSIDE_LOOKBACK, UNEXPECTED_UNIT, UNEXPECTED_CODE_SYSTEM,
CONFLICTING_VALUES, ATTESTATION_ONLY) and, except Missing and Attestation required,
references (ResourceType/id) to the evidence used.

## 7. Output: QuestionnaireResponse
- FHIR R4 QuestionnaireResponse referencing the Questionnaire canonical URL,
  status "in-progress" (a person must review before it is complete).
- Answers only for items whose status is Met or Not met and whose answer is
  derivable from the evidence. No answer for Needs review, Missing or
  Attestation required.
- Each answer carries the DTR information-origin extension
  (http://hl7.org/fhir/us/davinci-dtr/StructureDefinition/information-origin) with
  source "auto-client" and no author. Evidence references stay in the gap report
  (D-002).

## 8. Output: gap report (JSON)
Per item: linkId, item text, status, reason code, evidence references, and the
policy criterion number. Plus summary counts per status, the as_of date, the
policy version and the Questionnaire version. The gap report is the single source
of facts for the wording layer.

## 9. Wording layer (optional)
- Purpose: a short plain-language note for the coordinator: what is missing or
  needs review, and why each matters, citing policy criterion numbers.
- Payload: built from the gap report through a strict schema that rejects extra
  fields: item IDs, item text, statuses, reason codes, policy excerpts. No patient
  record, identifiers, dates of birth or free text from the record (D-001).
- Approval gate: the user sees the exact serialized payload and must approve it
  before any network call. Without approval or an API key, the deterministic
  template note is shown.
- Validator: rejects the model's note if it mentions an item ID not in the gap
  report, states a status different from the gap report, includes a number or date
  not present in the payload, or uses banned phrases (e.g. "approved", "will be
  approved", "meets medical necessity", "recommend" a treatment). On rejection or
  API error: deterministic template note, with the reason shown.
- The model never sets or changes a status.
- Model choice, parameters and limits are set and re-verified in Step 7.

## 10. App
Local-only Streamlit app bound to localhost: choose a synthetic patient and as_of
date, see the item table with statuses, reasons and evidence, view the
QuestionnaireResponse and gap report JSON, preview and approve the payload, see the
note. Works fully offline except the approved wording call.

## 11. Non-functional requirements (each backed by a test)
- Synthetic-only: untagged bundles rejected; CI fails on untagged fixtures.
- No free text: narrative and note content never reach the engine or payload.
- Payload construction: canary strings planted in names, identifiers and dates never
  appear in the serialized payload.
- Determinism: repeated runs on the same inputs give byte-identical outputs.
- Stateless: no runtime writes to disk.
- No network calls except the approved wording call.

## 12. Success measures
Defined with decision rules in docs/EVAL_PLAN.md (Step 3) before any evaluation runs.
Headline gate: zero false Met on the held-out set.

## 13. Risks and mitigations
- Engine graded on cases its author wrote: held-out cases are written from this spec
  and the policy before the engine exists, frozen and hashed.
- Synthetic policy may look clinically authoritative: it is labeled synthetic
  throughout and is not based on any real payer's policy text.
- Over-trust in the note: the table and evidence are primary; the note is secondary
  and validated; no approval predictions.
- Independence: public standards only, synthetic data, no notes processing (README).

## 14. Known limitations (carried to README)
Not DTR-conformant (no CQL, no SMART launch, no adaptive forms); one payer and one
service; no unit conversion; simplified code matching (exact code-system and code
lists); handwritten synthetic patients rather than realistic population data.

## 15. Open items to verify before use
See docs/standards-notes.md, "Not yet verified".
