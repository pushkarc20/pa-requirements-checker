# Changelog

## Unreleased

### Changed
- Standards re-check of 2026-12-11 (docs/standards-notes.md S19 to S22): the standards
  part of CMS-0062 is final as CMS-0062-F, in the FY 2027 IPPS final rule; the drug
  provisions are still proposed; CMS's recommended-guides page still lists CRD, DTR and
  PAS 2.0.1 and 2.1.0. README standards bullet corrected to match.

## 0.1.0 (2026-12-01)

First release. Synthetic data only.

### Added
- Plan, specification and evaluation plan with decision rules, committed before any test
  case or engine code (docs/PLAN.md, docs/SPEC.md, docs/EVAL_PLAN.md).
- Synthetic payer policy SHP-PA-CPAP-001 v0.1.1 with FHIR Questionnaire, rules and
  approved wording (D-002, D-003, D-006).
- 20 dev and 10 held-out synthetic patients; the held-out set is frozen by SHA-256.
- Allow-list FHIR parser, rules engine, QuestionnaireResponse and gap report (D-004).
- Held-out run 1: all gates passed (raw results committed in 60cd1db).
- Wording layer: payload with approval gate, note validator, template fallback and an
  Anthropic client copied from Project A (D-001, D-005, D-006).
- Wording comparison run 1 with hand review and a reported-only LLM judge; decision:
  template-only (D-007, D-008; commits c8fd171, f1cbfd1, cbac774, 1fce10e, 5c9fddf).
- Local Streamlit app with an off-by-default, approval-gated AI panel (D-009).
- Requirements lock used by CI; tests for no disk writes or network use during a check;
  secret-scan test.

### Known limitations
See README, "Limitations".
