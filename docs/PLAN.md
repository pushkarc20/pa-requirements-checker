# Project B plan: Prior Authorization Documentation Requirements Checker

Status: approved 2026-11-27. Changes to scope are recorded in docs/DECISIONS.md.

## Summary
A provider-side tool that checks a synthetic structured patient record against a
synthetic payer's prior authorization documentation questionnaire. Code decides
every item's status and pre-populates a FHIR QuestionnaireResponse; a language
model only words a "what's missing" note, after the user approves the exact payload.
The workflow is modeled on (not conformant with) the HL7 Da Vinci DTR guide.

## User and problem
- User: a prior authorization coordinator at an outpatient practice, preparing a
  request before submission.
- Problem: payer documentation requirements are checked against the chart by hand;
  missing or stale items cause pended requests, denials and rework.
- Question answered: "Before I submit, what does the record already show, and what
  is missing?"

## Scenario
One synthetic payer, one service: CPAP for obstructive sleep apnea (synthetic
policy; criteria are mostly structured: diagnosis code, sleep study result and
date, recent qualifying encounter). Prior authorization being required is a fixed
input (the CRD step is out of scope).

## MVP
Input: synthetic FHIR R4 (4.0.1) Bundle shaped to US Core 6.1.0, plus the synthetic
payer's policy, Questionnaire and rules. Output: per-item statuses with evidence,
a pre-populated QuestionnaireResponse, a gap report, and an optional model-worded note.

## User stories
1. See every questionnaire item marked Met / Not met / Missing / Needs review /
   Attestation required, with the record entries that support it.
2. Get a pre-filled QuestionnaireResponse containing only record-backed answers.
3. Get a short note listing what is missing and why it matters, citing the policy.
4. See and approve the exact payload before anything leaves the machine; if declined
   or the API fails, get a deterministic template note.
5. As a reviewer, read the spec, evaluation results and limitations, and run the tests.

## Item statuses (decided by code only)
- Met: qualifying data found; evidence references listed.
- Not met: data present and fails the criterion.
- Missing: no relevant data.
- Needs review: ambiguous (outside lookback, unexpected unit or code system,
  conflicting values).
- Attestation required: the record cannot answer by design; never auto-filled.

## Cut list (explicitly out of scope)
CRD and CDS Hooks; PAS submission and X12 278; SMART launch / OAuth; FHIR server;
real CQL execution; adaptive questionnaires; attachments; multiple payers or
services; continuation and adherence criteria; drug prior authorization; appeals;
Synthea; hosting or deployment; HIPAA readiness; any free-text or clinical notes
processing.

## Architecture and data flow
1. Inputs: synthetic Bundle; policy/policy.md, policy/questionnaire.json,
   policy/rules.yaml (one deterministic check per item).
2. Allow-list parser: keeps only needed fields of Condition, Observation, Encounter,
   Procedure, Coverage and minimal Patient; drops all narrative and note fields,
   names and identifiers; rejects bundles without the synthetic-data tag.
3. Rules engine: per item, status + evidence references + reason code.
4. Outputs: QuestionnaireResponse and gap report.
5. Wording layer: payload = item text, statuses, reason codes, policy excerpts (no
   patient record). Validator checks every item ID, status, number and date, and
   blocks banned phrases (e.g. "approved", "meets medical necessity").
   Deterministic template fallback.
6. Local-only Streamlit app: pick patient, view items and evidence, view
   QuestionnaireResponse JSON, preview payload, approve, get note.

## Evaluation design (plan and decision rules committed before any run)
- Engine dev set: about 20 synthetic patients covering item x status, plus edge
  cases (threshold boundary, stale dates, unit variants, wrong code system,
  conflicting duplicates).
- Engine held-out set: about 10 patients written from the policy text only, before
  the engine exists; frozen; SHA-256 hash committed; run once.
- Metrics: zero false "Met" on held-out (hard gate for publishing); per-item
  accuracy; missing-item recall.
- Wording: validator pass rate; fallback rate; faithfulness via LLM judge (limits
  stated) plus full hand review; Sonnet 5.5 vs Haiku 5.5 cost and quality, using the
  Project A decision rule. Model IDs and API behavior re-verified at that step.

## Privacy and safety (each claim has a test)
- Synthetic data only; CI fails on fixtures without the synthetic tag.
- No free text reaches the engine or the payload.
- No patient record or identifiers in the model payload; fail-closed leak guard.
- User approves the exact payload before sending.
- Stateless: nothing written to disk at runtime.
- The model cannot change a status; the validator enforces this.
- Scope is documentation completeness only: no approval prediction, no clinical
  recommendations.
- Dedicated API workspace and key with a spend limit; .env ignored; secret scan in CI.

## Independence
Public standards only; synthetic payer policy and patients; no free-text clinical
notes processing; no employer knowledge, workflows or vocabulary. Stated in README.

## Repository structure (MIT; private until the quality bar is met)
    README.md LICENSE SECURITY.md CHANGELOG.md pyproject.toml requirements.lock.txt
    .env.example .gitignore app.py
    .github/workflows/ci.yml
    docs/      SPEC.md PLAN.md EVAL_PLAN.md DECISIONS.md standards-notes.md
    policy/    policy.md questionnaire.json rules.yaml
    fixtures/  patients/dev/ patients/heldout/ HELDOUT.sha256
    src/pacheck/ parse.py models.py rules.py engine.py qr.py summary.py payload.py
    scripts/   freeze_heldout.py run_eval.py
    tests/

## Steps (each ends with git status / git log verification)
Day 1: spec and test cases first
0. Repo, venv, ruff, pytest, CI skeleton; decide whether to depend on or copy
   from healthcore (inspect its pyproject and the v0.2.0 tag first).
1. docs/SPEC.md and docs/standards-notes.md (citations with check dates).
2. Synthetic policy, Questionnaire and rules.
3. docs/EVAL_PLAN.md with decision rules; held-out patients frozen and hash
   committed, before any engine code.
Day 2: engine
4. Allow-list parser plus privacy, free-text and synthetic-tag tests.
5. Rules engine and QuestionnaireResponse; dev set passing.
6. Single held-out run; results recorded.
Day 3: wording and polish
7. Model note, validator, fallback, payload approval (mocked tests, then one small
   live Sonnet vs Haiku comparison).
8. Streamlit app.
9. README (independence, limitations), CI green, tag v0.1.0, make public if the
   bar is met.

## Quality bar for publishing
CI green; ruff clean; zero false "Met" on held-out; a test for every privacy and
safety claim; honest limitations.

## Standards notes to carry into the spec (checked 2026-11-27; re-verify before citing)
- CMS-0057-F Prior Authorization API: compliance generally from January 1, 2027
  (Medicaid managed care: rating periods beginning on or after that date).
- Required standards include FHIR 4.0.1; US Core 3.1.1 adoption expired
  January 1, 2026 (45 CFR 170.215); CMS lists 3.1.1 (expired) and 6.1.0.
- CMS-0062-P (proposed April 2026) extends prior authorization requirements to
  drugs and updates standards; final status not yet verified.
- Da Vinci DTR latest published version appears to be 2.2.0 (sources disagree);
  CRD 2.2.1. To confirm.
- Original Medicare's exclusion from the rule: to re-verify.
- fhir.resources has no R4 package since 7.0 (R4B only), so we use our own
  allow-list models.
