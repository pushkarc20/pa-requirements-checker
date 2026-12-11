# Evaluation plan and decision rules

Version: 1.0 · Committed before any held-out case or engine code exists.
Changes after this commit are recorded in docs/DECISIONS.md and never applied
retroactively to results already produced.

## 1. What is evaluated
A. Engine statuses: one status and reason code per patient per item (C1 to C6).
B. QuestionnaireResponse answers: presence and value per item.
C. Wording layer (Step 7): the model-written note.
Out of scope: clinical correctness of the synthetic policy itself.

## 2. Datasets
- Dev set (fixtures/patients/dev/): about 20 synthetic patients, written alongside
  the engine and used freely while building. Dev results are never headline results.
- Held-out set (fixtures/patients/heldout/): 10 synthetic patients written from
  policy/policy.md and docs/SPEC.md only, before any engine code exists.
- Each case is two files: H01.bundle.json (FHIR R4 Bundle with the synthetic tag)
  and H01.expected.json (as-of date, purpose, and per item: status, reason,
  evidence references, answer or no answer).
- Status vocabulary: met, not_met, missing, needs_review, attestation_required.

## 3. Freezing the held-out set
- A manifest lists the SHA-256 of every held-out file (sorted by path); the SHA-256
  of that manifest is stored in fixtures/HELDOUT.sha256.
- A CI test recomputes the hash and fails on any change.
- The held-out set is frozen in a commit that precedes the first engine commit.
- Any later change to the held-out set creates a new version (v2) recorded in
  DECISIONS.md; results on v1 stay as reported.

## 4. Unit of analysis
Patient x item: 10 x 6 = 60 judgments. C6 is always attestation_required by
design, so metrics are reported for C1 to C5 (50 judgments) and separately for C6.

## 5. Metrics and decision rules (engine, held-out set)
| ID | Metric | Rule | Type |
|----|--------|------|------|
| E1 | False Met: predicted met where expected is not met | must be 0 | hard gate |
| E2 | Invented answers: an answer present where expected has none | must be 0 | hard gate |
| E3 | C6 handled as attestation_required with no answer, all 10 patients | must be 10/10 | hard gate |
| E4 | Status accuracy, C1 to C5 (exact status match) | at least 0.95 (no more than 2 of 50 wrong) | gate |
| E5 | Answer accuracy where an answer is expected | at least 0.95 | gate |
| E6 | Determinism: two runs give byte-identical outputs | must pass | gate |
| E7 | Reason-code accuracy among correct statuses | reported | no gate |

Publishing requires all gates to pass on the first held-out run (section 7).

## 6. Held-out coverage plan
The 10 cases must jointly include, at least once each:
- Every item reaching Met, and every item except C6 reaching a non-Met status.
- C1: active SHP coverage; cancelled SHP coverage; coverage with another payer only
  (Missing); as-of date outside the coverage period.
- C2: G47.33 active and confirmed; G47.30 only (DIAGNOSIS_NOT_SPECIFIC); provisional
  G47.33; local code "OSA" (Needs review); resolved G47.33 next to active G47.33 (Met).
- C3: qualifying value; value below 15; two in-window values on both sides of 15
  (CONFLICTING_VALUES); result exactly 365 days before as-of (in window) and one
  366 days before (stale); LOINC 69990-0 only (Missing); preliminary; comparator;
  unexpected unit.
- C4: finished AMB in window; VR only (Not met); AMB 181 days before (stale);
  planned encounter only (Missing).
- C5: 18th birthday on the as-of date (Met); age 17 (Not met); year-only birth date
  (Needs review); no birth date (Missing).
- At least one patient with every C1 to C5 item Met (a complete record).
- At least one resource with status entered-in-error, which must be ignored.

## 7. Procedure
1. Freeze the held-out set (section 3) before the engine exists.
2. Build the engine against the dev set only.
3. Run the held-out set once with scripts/run_eval.py. The runner verifies the hash
   first and refuses to run if a first-run results file already exists.
4. Commit raw results (docs/results/heldout-v1-run1.json) and a summary
   (docs/EVAL_RESULTS.md) as they are, before any engine change.
5. Disagreements are adjudicated by the project owner against policy/policy.md.
   Each ruling (engine error or label error) is logged with the policy text relied
   on. Raw and adjudicated numbers are both reported; raw numbers are the headline.
6. If gates fail: fix the engine using dev cases only. Later held-out runs are
   labeled post-hoc, reported next to run 1, and never replace it.

## 8. Wording layer (Step 7): decision rules, fixed now
Inputs: gap reports from all dev and held-out patients. Each note is checked by the
validator, and every note that passes is reviewed by hand.
| ID | Metric | Rule |
|----|--------|------|
| W1 | Validator pass rate | reported per model |
| W2 | Faithfulness failures in hand review among validator-passed notes (any wrong status, item, number, date, or approval/clinical claim) | must be 0 to ship a model |
| W3 | Template fallback correct whenever the validator rejects or the API fails | must be 100% |
| W4 | Cost and latency per note | reported per model |
| W5 | LLM-judge agreement with hand review | reported; the judge never overrides hand review |
Model choice: use claude-haiku-5-5 if W2 = 0, its W1 is at least 0.90, and its W1 is
no more than 5 points below claude-sonnet-5-5's; otherwise use claude-sonnet-5-5 if
its W2 = 0 and its W1 is at least 0.90; otherwise ship template-only as the default
and say so. Model IDs and API behavior are re-verified before the run.

## 9. Limitations of this evaluation
- The same author writes the held-out cases and the engine; independence comes from
  timing (frozen first) and owner adjudication, not separate authorship.
- Small, synthetic, handwritten set; results show the engine follows the written
  policy, not real-world performance.
- Deterministic engine: high accuracy is expected; the value of the evaluation is in
  the hard gates and in catching spec ambiguities.

## 10. Validator v2 and wording run 2: decision rules, fixed before any code (2026-12-11)
Why: run 1 showed that the validator missed wrong counts in the headline (10 of the 12
hand-review failures; docs/EVAL_RESULTS.md). Run 1 stays as reported. Details: D-011.

Replay: validator v2 on the saved run-1 notes, with no model calls.
| ID | Metric | Rule |
|----|--------|------|
| V1 | Run-1 notes failed in hand review for a wrong count (10: Haiku H02, D19, D09, D05, D04, D12, H07, D07; Sonnet D09, H08) that v2 rejects | must be 10/10 |
| V2 | Run-1 notes passed in hand review (39) that v2 rejects | must be 0 |
| V3 | Template note passes v2, for all 27 payloads | must be 27/27 |
| V4 | The two added-fact failures (D18, both models) that v2 rejects | reported; not expected |
The replay is not independent evidence: v2 is designed with these notes in view. If V1,
V2 or V3 fails, v2 is fixed and the replay repeated; every replay is reported. Run 2
starts only after a replay passes.

Run 2: new model calls.
- The same 27 payloads (docs/results/wording-payloads.json, SHA-256 unchanged), the same
  prompt, models and settings (D-005), and validator v2. One run per model.
- Metrics W1 to W4 and the model-choice rule are those of section 8, unchanged. Because
  v2 rejects wrong counts, such errors now lower W1 instead of reaching hand review.
- No LLM judge in run 2; W5 is not measured.
- Run 2 is reported next to run 1 and never replaces it.
