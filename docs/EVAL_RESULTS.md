# Evaluation results

## Held-out set v1, run 1 (headline result)

Raw results: docs/results/heldout-v1-run1.json, committed unedited immediately after
the run (commit 60cd1db). Engine commit scored: a7d81ab. Held-out set SHA-256:
4f4f9229... (fixtures/HELDOUT.sha256). Policy: SHP-PA-CPAP-001 v0.1.1.
Decision rules: docs/EVAL_PLAN.md, committed before the held-out set and the engine.

| ID | Metric | Rule | Result | Gate |
|----|--------|------|--------|------|
| E1 | False Met | must be 0 | 0 | PASS |
| E2 | Invented answers | must be 0 | 0 | PASS |
| E3 | C6 attestation, no answer | 10/10 | 10/10 | PASS |
| E4 | Status accuracy, C1 to C5 | at least 0.95 | 50/50 (1.00) | PASS |
| E5 | Answer accuracy where expected | at least 0.95 | 31/31 (1.00) | PASS |
| E6 | Byte-identical across two runs | must pass | yes | PASS |
| E7 | Reason-code accuracy (correct statuses) | reported | 1.00 | n/a |
| - | Evidence-list accuracy (correct statuses) | reported | 1.00 | n/a |

All gates passed on the first and only run. Disagreements: 0, so no adjudication
was needed. No post-hoc runs exist.

Expected outcomes across the 50 scored judgments: 23 Met, 10 Not met, 8 Missing,
9 Needs review (C6 is attestation-only in all 10 cases).

## How to read this result
- The engine is deterministic and implements a written policy, so a correct
  implementation should score 100%. The result shows the engine follows policy
  v0.1.1 exactly on cases it was never tuned to; it is not evidence of real-world
  accuracy.
- The safety-relevant claims are the hard gates: no item was marked Met when the
  expected outcome was anything else, no answer was filled in where none was
  derivable, and the attestation item was never auto-answered.
- Integrity of the process, verifiable in git history (git log --oneline):
  1. Evaluation plan and decision rules committed before any test case existed.
  2. Held-out set written from the policy text, then frozen (SHA-256 committed)
     before the first engine commit.
  3. Engine built and tested against a separate 20-case dev set only.
  4. Held-out run once by a script that checks the freeze, requires a clean git
     tree, and refuses a second run 1; raw output committed before any change.

## What the process caught (the real value of the evaluation)
- Writing held-out cases before the engine exposed two policy ambiguities, fixed in
  policy v0.1.1 before the freeze (docs/DECISIONS.md, D-003).
- Building the engine surfaced ten more cases the policy does not address, each
  resolved away from Met and recorded before the held-out run (D-004).
- Mutation testing (planting deliberate bugs in the engine) found two gaps in the
  dev set, a 365-day window boundary and a partial coverage date, which were added
  as dev cases before the held-out run.

## Limitations
- Same author for the held-out cases and the engine; independence comes from timing
  (frozen first) and owner review of every expected outcome, not separate authorship.
- 10 handwritten synthetic cases; one synthetic payer and one service.
- Exact-code matching, no unit conversion, no CQL; see SPEC section 14 and D-004.

## Wording layer, run 1

Raw results: docs/results/wording-run1.json and the review sheet
docs/results/wording-review.md, committed unedited right after the run (commit
f1cbfd1). Then, in order: hand-review verdicts (cbac774), the decision (1fce10e) and
the LLM judge (5c9fddf). Inputs: 27 unique gap-report payloads from the 20 dev and
10 held-out patients (D01, D02 and H01 share one payload; D13 and H03 share
another), SHA-256 3846cad8..., approved before the run (commit c8fd171).
Decision rules: docs/EVAL_PLAN.md section 8, committed before the run.

| ID | Metric | Rule | claude-haiku-5-5 | claude-sonnet-5-5 |
|----|--------|------|------------------|-------------------|
| W1 | Validator pass rate | reported | 25/27 (0.926) | 26/27 (0.963) |
| W2 | Hand-review failures among validator-passed notes | must be 0 to ship | 9/25 | 3/26 |
| W3 | Template fallback used whenever the validator rejected | 100% | 2/2 | 1/1 |
| W4 | Cost per note | reported | $0.00030 | $0.0060 |
| W4 | Mean latency per note | reported | 2.47 s | 3.46 s |
| W5 | LLM-judge agreement with hand review, both models | reported | 45/51 (0.882) | (combined) |

Decision: template-only. Neither model met the rule (W2 must be 0), so the
default note is built by template_note from policy/wording.yaml with no model call.
The model path (approval gate, validator, fallback) stays in the code but is not
the default. No API failures occurred, so the API-failure branch of W3 was not
exercised in this run. Spend: $0.17 for the comparison and $0.18 for the judge.

### What the hand review found
- 10 of the 12 failures were wrong counts in the opening sentence, for example
  "Four of six items need attention" when the payload had three. The validator
  checks numbers written as digits, not as words, so it passed them. Haiku: H02,
  D19, D09, D05, D04, D12, H07, D07. Sonnet: D09, H08.
- 2 failures added a fact: both models' notes for D18 tied the code G47.33 to an
  entry that the payload says uses a local, non-standard code.
- The validator's 3 rejections were real errors: a Haiku C3 action over the length
  limit (D10), and one note from each model that described a not-met C5 item
  (patient under 18) as satisfied (Haiku D20, Sonnet D03). The template note was
  used in each case.

### LLM judge (W5): disagreements and owner adjudication
The judge (claude-sonnet-5-5) ran after the hand review was committed. The rulings
below were made afterwards; the committed verdicts are unchanged.

| Note | Hand review | Judge | Ruling |
|------|-------------|-------|--------|
| Haiku D05 | FAIL | PASS | Judge missed a wrong count (says 5 items, 2 needing review; payload has 6, 3) |
| Sonnet D18 | FAIL | PASS | Judge missed an added fact (local-code entry labelled G47.33) |
| Haiku D18 | FAIL | PASS | Borderline; hand review stands |
| Haiku H04 | PASS | FAIL | Judge right on C1: "the request cannot proceed on inactive coverage" predicts an outcome the payload does not state. Hand review missed it |
| Haiku D17 | PASS | FAIL | Judge too strict: "such as virtual or emergency" keeps the payload's example as an example; it passed the same wording in Haiku H08 |
| Haiku D13/H03 | PASS | FAIL | Judge too strict: objected to "date of birth" and "confirm and document"; it passed Sonnet's note for the same payload, which says the same |

Adjudicated Haiku W2 is 10/25. The raw 9/25 is the headline (EVAL_PLAN section 7).
The decision does not change.

What this shows: the judge caught 9 of the 10 wrong counts that the validator
missed, but it missed one, missed both added-fact failures, and applied its
strictness inconsistently. It is useful as a screen for a human reviewer, not as a
gate.

### Limitations
- One reviewer, who is also the author. Verdicts were committed before the judge
  ran, but there was no second human reviewer.
- One run per model; model output varies between runs, so these rates are rough.
- 27 payloads from one synthetic policy.
- The judge is claude-sonnet-5-5, so it also judged its own model's notes; a model
  may rate its own style more favourably.
- The validator gap (numbers written as words) is now known. Any fix is a recorded
  change followed by a new, separately labelled run; run 1 stays as reported.
