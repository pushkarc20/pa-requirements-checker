# Decisions

Each entry records a scope or design decision made after the plan was approved
(docs/PLAN.md). Entries are append-only; a reversed decision gets a new entry.

## D-001: Reuse from Project A by copying two files, not by depending on it (2026-11-27)

Context
- healthcore lives inside the eob-explainer package (tag v0.2.0, commit 935cf4d, MIT).
- Installing it would pull the whole EOB app and its required dependencies,
  including presidio-analyzer and streamlit; the privacy guard also needs a spaCy model.
- healthcore imports nothing from the EOB app, so its modules can be reused on their own.

Decision
- At Step 7, copy healthcore/llm/base.py and healthcore/llm/anthropic_client.py into
  this repo, each with a header naming the source repo, tag, commit and license.
- Do not reuse the Presidio-based leak guard. Instead, the model payload is a strict
  schema (extra fields rejected) containing only item IDs, statuses, reason codes and
  policy excerpts, plus a canary test: unique marker strings planted in a synthetic
  patient's names, identifiers and dates must never appear in the serialized payload.

Why
- Project B never sends patient records or free text to the model, so detection is
  replaced by construction: the payload cannot carry what its schema does not allow.
- Avoids a heavy NLP dependency on an 8 GB machine for little benefit.

Consequences
- Plan line "Project A's leak guard fails closed" is superseded by the schema guard
  and canary test above.
- Two copies of the LLM client can drift; the provenance header makes this visible.
  Extracting healthcore into its own package is out of scope.

Alternatives considered
- Depend on eob-explainer at v0.2.0: rejected (installs the full app and Presidio).
- Copy the privacy package too: rejected (requires Presidio and spaCy; not needed
  given the payload design).

## D-002: Conflict check only where enabled; declared non-standard codes (2026-11-27)

Context
- SPEC v0.1 section 6 applied "conflicting values" to every item. For coverage and
  diagnosis, records legitimately hold history (an old cancelled coverage, a
  resolved diagnosis) next to current entries; treating that as a conflict would
  send most patients to Needs review.
- SPEC v0.1 named "a code from an unexpected code system" without saying how the
  checker recognizes such a code as relevant.

Decision
- The conflict check runs only for items whose rule enables it; in policy v0.1.0
  that is C3 (sleep study result) only.
- Non-standard codes are declared per item in rules.yaml (the synthetic local code
  system); only declared codes trigger UNEXPECTED_CODE_SYSTEM.
- QuestionnaireResponse answers carry DTR's information-origin extension with source
  "auto-client" (resolves the SPEC v0.1 section 7 open item).

Consequences
- SPEC updated to v0.2 (sections 6 and 7). policy/policy.md is the authority for
  item-specific rules.
- An undeclared non-standard code is not recognized and yields Missing, not Needs
  review. Still never Met; listed as a limitation.

## D-003: Policy v0.1.1 clarifications found while writing held-out cases (2026-11-27)

Context
- Writing held-out cases from policy v0.1.0 exposed two ambiguities:
  1. Condition has no status element; entered-in-error is recorded in
     verificationStatus, which C2 otherwise treats as "not confirmed" (Not met).
  2. "Evidence listed: the resources used in the deciding step" did not say which
     resources each step uses.

Decision
- A Condition with verificationStatus "entered-in-error" is ignored like any other
  entered-in-error resource.
- Evidence per deciding step: (a) every needs-review resource, whatever its reason;
  (b) every qualifying and non-qualifying resource; (c) the qualifying resources;
  (d) the non-qualifying resources; (e) the stale resources. C5 cites the Patient.
  Missing and Attestation required cite nothing.
- Policy version 0.1.1 (wording clarification; no criterion changed). Questionnaire
  items are unchanged, so the Questionnaire version stays 0.1.0.
- New test: rules.yaml policy_version must equal the version in policy.md.

Consequences
- Made before the held-out set is frozen and before any engine code exists, so no
  result is affected.

## D-004: Engine interpretations where the policy is silent (2026-11-28)

Context
- Building the engine against the dev set surfaced inputs that policy v0.1.1 does
  not address. Each is resolved conservatively (never toward Met) and recorded here
  before the held-out set is run. No held-out expected label depends on them.

Decision
- Dates that are not a full, valid calendar date (year-only, year-month, or an
  impossible date such as 1988-02-30):
  - C3 effectiveDateTime: DATE_UNSUPPORTED (Needs review).
  - C4 period.start: the encounter is ignored, as if it had no start.
  - C5 birthDate: IMPRECISE_DATE (Needs review).
  - C1 period start or end: the coverage does not qualify (COVERAGE_NOT_ACTIVE).
- C1: an SHP coverage with no status, or any status other than "active", does not
  qualify (COVERAGE_NOT_ACTIVE).
- C4: an encounter with no class, or AMB from another code system, is
  NOT_AMBULATORY.
- Codings: a resource is relevant if any of its codings matches the item's codes. If
  it carries a qualifying standard code, any non-standard code on it is disregarded.
- C3 order of checks per result: ignored statuses and dates after the as-of date
  first, then the window (stale results are set aside, policy step 2), then review
  reasons (policy step 3). A missing or partial date cannot be placed in the window,
  so it is DATE_UNSUPPORTED. A stale preliminary result is therefore stale, not
  Needs review.
- Each needs-review resource takes the first applicable reason in the item's order;
  the item takes the first reason in that order across its resources.
- Bundle rejections beyond SPEC 5: more than one Patient, a resource without an id,
  duplicate resource ids, and wrongly typed fields.
- as_of must be a calendar date; a timestamp is rejected.
- The QuestionnaireResponse and gap report builders share src/pacheck/outputs.py
  (the plan named qr.py).

Consequences
- Each interpretation has a dev case; a test plants bugs to confirm they are caught.
- Listed in README limitations where a real payer policy would need to decide.
