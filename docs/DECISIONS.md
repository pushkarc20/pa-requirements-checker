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

## D-005: Model settings and the copied client, fixed before any live call (2026-11-28)

Context
- Step 7 compares claude-sonnet-5-5 and claude-haiku-5-5 under the rules in
  docs/EVAL_PLAN.md section 8. The settings must be fixed before the comparison.
- Facts checked in the Claude API docs on 2026-11-28 (platform.claude.com):
  - Both models reject non-default temperature, top_p and top_k with a 400 error.
  - Thinking is on by default and its tokens count toward max_tokens.
  - Sonnet 5.5 rejects thinking "disabled"; its lowest setting is "between_tools"
    (effort high or below). Haiku 5.5 accepts "disabled" at effort high or below.
  - Effort is set with output_config.effort; structured JSON output with
    output_config.format (type json_schema). Both models support it.
  - JSON schemas are cached separately from message content; they must hold no
    patient data. Ours hold only item IDs (C1 to C6).
  - Price per million tokens: Sonnet 5.5 $2 input / $10 output; Haiku 5.5 $0.10 /
    $0.50 for prompts up to 100,000 tokens (about 95% cheaper).
  - Neither model is a Covered Model (those needing 30-day retention are the Fable
    and Mythos families).

Decision
- Settings (src/pacheck/llm/anthropic_client.py, MODEL_SETTINGS):
  - claude-sonnet-5-5: effort "low", thinking {"type": "between_tools"}.
  - claude-haiku-5-5: effort "low", thinking {"type": "disabled"}.
  - No sampling parameters, ever. Structured JSON output for the note.
  Why: the note is a short, constrained wording task over facts the engine already
  decided; up-front thinking adds cost and latency without changing those facts.
- Client copied from Project A v0.2.0 (D-001) with these changes: a thinking setting,
  an optional JSON schema on complete(), a for_model() constructor that refuses
  models without recorded settings, a provenance header, 100-character lines. The
  Ollama client is not copied (Project B is cloud-only for the wording layer).
- Dependency: anthropic==2.14.0 (latest on PyPI, released 2026-11-24).

Consequences
- Changing a model or setting after the comparison starts requires a new decision
  entry, and results under the old settings stay as reported.

## D-006: Note format, validator rules, template fallback and approval gate (2026-11-28)

Context
- SPEC 9 describes the wording layer; these are the concrete rules, fixed before any
  live call so the Step 7 comparison (EVAL_PLAN section 8) is judged against them.

Decision
- Approved wording: policy/wording.yaml holds one requirement sentence per item and
  one explanation per reason code, written from policy/policy.md. The payload and the
  template note both use it. (SPEC 9 said "policy excerpts"; this is the same idea in
  plain language, with a test that every item and reason code is covered.)
- Payload: policy ID and, per item, link_id, requirement, status, reason code and
  explanation. Nothing else (no values, dates, resource ids, answers or names).
- Approval gate: the model is called only when the user approved the SHA-256 of the
  exact payload text that will be sent. No approval, or a different hash: nothing is
  sent and the template note is shown.
- Note format: structured JSON {headline, items[{link_id, status, action}]}, one item
  per payload item whose status is not "met", in payload order. The schema has item
  ID and status enums and no patient data. Fixed system prompt in src/pacheck/summary.py.
- Validator: the reply must parse into that shape; items and statuses must equal the
  payload's non-met items exactly; numbers must already be in the payload (or be a
  count from 0 to 6); no dates; no unknown item IDs and no other item's ID inside an
  action; no wording about approval, denial, likelihood, guarantees, medical
  necessity, recommendations or prescribing; an action may not say a not-met item is
  met or satisfied; headline at most 40 words, each action at most 50.
- Template fallback: a count headline plus the approved explanation for each item;
  tested to pass the same validator for every dev case (EVAL_PLAN W3).
- max_tokens 1500 per call.

Consequences
- The validator is deliberately strict. A false rejection shows the template note and
  lowers W1 (pass rate); it never shows a wrong note.
- The validator cannot judge meaning. Every model note that passes it is still
  reviewed by hand (EVAL_PLAN W2) before a model is chosen.

## D-007: How the wording comparison runs, fixed before any live call (2026-11-28)

Context
- EVAL_PLAN section 8 sets the metrics and the model-choice rule. These are the
  operating details, recorded before scripts/compare_models.py is run.

Decision
- Inputs: the payloads built from all 30 gap reports (20 dev, 10 held-out). Identical
  payloads are sent once per model (27 unique of 30); each record lists its cases.
- Approval: the owner reviews and commits docs/results/wording-payloads.json, then
  passes its SHA-256 to the run command. The script refuses if the hash differs, if
  payloads rebuilt from the fixtures differ from the file, if the git tree is not
  clean, or if a run already exists. Each call still goes through the per-payload
  approval gate (D-006).
- W1 (validator pass rate) is over replies received; API failures are reported
  separately and count toward neither.
- W2 (hand review): every claude-haiku-5-5 note that passed the validator is reviewed
  first. claude-sonnet-5-5 notes are reviewed only if Haiku does not qualify, because
  the rule needs Sonnet's W2 only in that case; unreviewed notes are reported as such.
- W4: cost from reported token counts at the D-005 prices; latency is wall-clock time
  per call, including any SDK retries.
- "No more than 5 points below" is computed in percentage points, rounded to avoid
  floating-point edge effects.
- W5 (LLM judge) is dropped. Every note that passes the validator is reviewed by hand,
  and EVAL_PLAN already says a judge could never override that review, so a judge
  would add a third model call per note without being able to change the decision.
  This is a deviation from EVAL_PLAN section 8, recorded before the run.

Consequences
- Results are committed as produced: wording-payloads.json before the run;
  wording-run1.json and wording-review.md right after it; the filled-in review and
  wording-decision.json after hand review.

## D-008: Restore W5, a reported-only LLM judge (2026-11-28)

Context
- D-007 dropped W5. The owner chose to restore it before any live call, as a
  reported-only metric and a stated-limits LLM-judge example. This entry supersedes
  the W5 part of D-007; the rest of D-007 stands.

Decision
- Judge: claude-sonnet-5-5 with the D-005 settings, structured JSON
  {faithful, issues}, fixed prompt in scripts/compare_models.py.
- Order: the judge runs only after the owner's verdicts are complete and committed
  (clean git tree), so it cannot anchor the hand review.
- Scope: every hand-reviewed note. W5 is agreement between the judge and the owner
  over notes the judge answered; judge errors are counted separately. Disagreements
  are reported both ways (judge FAIL / owner PASS, and judge PASS / owner FAIL).
- The model choice comes only from W1 and W2 (EVAL_PLAN section 8); the judge never
  changes it. A test checks the decision is identical before and after judging.

Limits (stated with the result)
- Small sample (at most 54 notes); one judge model.
- When Sonnet notes are reviewed, Sonnet judges its own notes (self-preference risk).
- The judge sees the same payload and note as the owner; it is a cross-check of the
  hand review, not an independent ground truth.

Cost
- One Sonnet call per reviewed note; estimated well under $1 at D-005 prices.

## D-009: Local demo app with an off-by-default AI panel (2026-11-30)

Context
- Step 8 of the plan is a local Streamlit app. Wording run 1 chose template-only
  (docs/EVAL_RESULTS.md). The owner chose to keep the model path visible in the app
  as a clearly labelled experiment.

Decision
- Dependency: streamlit==1.67.0 (latest on PyPI, released 2026-11-05; needs Python
  3.11 or later), as an optional "app" extra so the core package stays small. CI
  installs it so the UI tests run.
- Local only: .streamlit/config.toml sets server.address to 127.0.0.1 and turns off
  usage statistics. Nothing is hosted.
- Inputs: only the 30 bundled synthetic cases (dev and held-out). There is no file
  upload, so no other data can enter through the app; the parser still requires the
  synthetic tag.
- Default note: the template note, with no model call.
- Experimental AI panel: shows the exact payload and its SHA-256. The send button
  stays disabled until the user ticks an approval box tied to that payload and
  model. generate_note (D-006) enforces the approval, validates the reply and falls
  back to the template. The panel says the model path was not chosen in evaluation,
  and it works only when ANTHROPIC_API_KEY is set; the app checks only that the
  variable exists, never its value.
- Structure: logic in src/pacheck/app_logic.py, tested without Streamlit; the page
  (app/streamlit_app.py) only displays. UI tests use Streamlit's AppTest, headless,
  with no network.

Consequences
- Showing held-out cases in the app does not affect results: the set is frozen and
  run 1 is already reported.
- Each AI send is one live call at D-005 prices (in wording run 1, about $0.0003 per
  note with Haiku and $0.006 with Sonnet). Notes produced in the app are not
  evaluation results.

## D-010: Release 0.1.0, and a SPEC correction on Procedure (2026-12-01)

Context
- SPEC 4.1 lists Procedure among the resource types read. No item in policy v0.1.1
  uses Procedure, and the parser built in Step 4 reads only Patient, Coverage,
  Condition, Observation and Encounter. This was found while writing the README.

Decision
- The parser stays as built: Procedure is ignored like any other unread resource type
  (tests/test_parse.py). This entry supersedes SPEC 4.1 on this point; the SPEC text is
  left as written. The README describes the actual behavior.
- Release 0.1.0: version set in pyproject.toml and src/pacheck/__init__.py, and the
  commit that passes CI is tagged v0.1.0.

Consequences
- No result is affected, because no item reads Procedure.

## D-011: Validator v2 (headline counts) and wording run 2, fixed before any code (2026-12-11)

Context
- In run 1, 10 of the 12 hand-review failures were wrong counts in the headline, written
  as words ("Four of six items need attention" when three did). The validator checks
  numbers written as digits, and it allows any digit from 0 to 6 anywhere, so the same
  error written in digits would also pass.
- Project A (eob-explainer, commit 654cdc9) closed a similar gap by rejecting money
  written in words. That approach does not fit here: a count written in words is fine;
  the problem is a wrong count.

Decision
- Validator v2 adds one check on the headline. Counts written as words (zero to twelve)
  or as digits are read, ignoring item IDs such as C4, and compared with the payload:
  - "N of M" or "N out of M": N must equal the number of items needing attention, and M
    the total number of items.
  - Otherwise, a count that starts the headline must equal the number of items needing
    attention.
  - A count followed within two words by a status (missing; review; attest or
    attestation; not met or unmet) must equal the number of items with that status.
  Every existing rule stays.
- Action texts are not count-checked: there, words such as "one" are usually not counts
  ("at least one sleep study"), and checking them would reject correct notes.
- Run 2 follows D-007, with its own files (wording-run2.json, wording-review-run2.md,
  wording-decision-run2.json); the run-1 files are not touched. The script refuses if a
  run-2 file exists, if the payload SHA-256 differs, or if the git tree is not clean.
  Model IDs, prices and API behavior are re-checked in current docs before the run.
- Hand review as in run 1: the same rubric and order (claude-haiku-5-5 first;
  claude-sonnet-5-5 only if Haiku does not qualify). The sheet names the model, as in
  run 1, so both runs are reviewed the same way.
- Replay and run-2 rules: EVAL_PLAN section 10.

Limits (stated with the result)
- The check reads count patterns, not meaning: "all six items", or a count phrased in a
  way it does not recognize, is not checked.
- Same payloads as run 1, and v2 was designed with the run-1 notes in view. One
  reviewer, who is also the author.

Cost
- About $0.17, the cost of run 1's comparison at D-005 prices. No judge.
