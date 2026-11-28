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

## Wording layer
Not yet evaluated. Decision rules are fixed in docs/EVAL_PLAN.md section 8 and will
be reported here after Step 7.
