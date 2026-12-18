# Prior authorization documentation requirements checker

![CI](https://github.com/pushkarc20/pa-requirements-checker/actions/workflows/ci.yml/badge.svg)

A provider-side tool that checks a patient record against a payer's prior authorization
documentation requirements before the request is submitted. Portfolio project.
For the product story (user, decisions, trade-offs, results), see the
[case study](docs/CASE_STUDY.md).

> **Synthetic data only.** Every patient is synthetic, and the payer policy is synthetic.
> Not for clinical, coverage or submission decisions.

## The problem

A prior authorization coordinator at an outpatient practice checks each payer
documentation requirement against the chart by hand. Missing or stale items lead to
pended requests, denials and rework. This tool answers one question: *"Before I submit,
what does the record already show, and what is missing?"*

## What it does

1. **Reads** a synthetic FHIR R4 (4.0.1) Bundle shaped to US Core 6.1.0 through an
   allow-list parser. It keeps only the fields it needs from Patient (birth date),
   Coverage, Condition, Observation and Encounter, drops all narrative, notes, names and
   identifiers, and rejects any bundle without the synthetic-data tag.
2. **Checks** it against a synthetic payer policy, SHP-PA-CPAP-001 v0.1.1 (initial CPAP
   for obstructive sleep apnea), with six items:
   - C1: active coverage with Synthetic Health Plan on the as-of date
   - C2: an active, confirmed diagnosis of obstructive sleep apnea (ICD-10-CM G47.33)
   - C3: a diagnostic sleep study with an obstructive apnea-hypopnea index (LOINC
     90563-8) of at least 15 events per hour in the past 365 days
   - C4: an in-person ambulatory evaluation in the past 180 days
   - C5: age 18 or older on the as-of date
   - C6: clinician attestation that CPAP instruction was given and a follow-up visit is
     planned (never answered from the record)
3. **Decides each item's status in code**: Met, Not met, Missing, Needs review or
   Attestation required, with a reason code and the evidence used. Ambiguity never
   resolves to Met.
4. **Produces** an in-progress FHIR QuestionnaireResponse (answers only where the record
   backs them, each marked with the Da Vinci DTR information-origin extension, source
   `auto-client`), a JSON gap report, and a coordinator note built from approved policy
   wording.
5. **Shows it all** in a local Streamlit app.

The workflow is modeled on HL7 Da Vinci DTR (a payer Questionnaire pre-populated from the
record, then reviewed by a person). It is not a DTR-conformant implementation.

## Independence statement

This project is independent of my employer. It uses public standards only (HL7 FHIR,
US Core, Da Vinci guides and public CMS rules), a synthetic payer policy and synthetic
patients. It contains no employer knowledge, workflows or vocabulary, and it does no
free-text clinical notes processing.

## Results

**Engine, held-out set (10 synthetic patients, frozen before the engine existed, run
once).** All gates passed on the first and only run. Full results:
[docs/EVAL_RESULTS.md](docs/EVAL_RESULTS.md).

| Gate | Rule | Result |
|------|------|--------|
| E1 False Met | must be 0 | 0 |
| E2 Invented answers | must be 0 | 0 |
| E3 C6 attestation left unanswered | 10/10 | 10/10 |
| E4 Status accuracy, C1 to C5 | at least 0.95 | 50/50 |
| E5 Answer accuracy | at least 0.95 | 31/31 |
| E6 Byte-identical across two runs | must pass | yes |

The engine is deterministic and implements a written policy, so 100% is the expected
result. The value of the evaluation is in the hard gates and in what the process
exposed: writing the held-out cases first found two policy ambiguities (D-003), and
building the engine surfaced ten cases the policy did not address (D-004). Each was
resolved away from Met and recorded before the held-out run
([docs/DECISIONS.md](docs/DECISIONS.md)).

**Wording layer (claude-haiku-5-5 vs claude-sonnet-5-5, 27 payloads).** The decision
rule was committed before the run: a model ships only with zero hand-review failures.

| | Haiku | Sonnet |
|---|---|---|
| Validator pass rate | 25/27 | 26/27 |
| Hand-review failures | 9/25 | 3/26 |
| Cost per note | $0.00030 | $0.0060 |

Neither model met the rule, so **the app uses the template note by default**. Most
failures were wrong counts written as words ("Four of six items…"), which the validator
did not catch. An LLM judge agreed with the hand review on 45 of 51 notes. It caught 9 of
the 10 wrong counts but missed both added-fact errors and applied its strictness
inconsistently, so it is reported as a screen for a human reviewer, not a gate.

## Privacy and safety: each claim has a test

| Claim | Test |
|-------|------|
| Untagged (non-synthetic) bundles are rejected; every fixture is tagged | tests/test_parse.py, tests/test_fixtures_synthetic.py |
| No free text, names or identifiers survive parsing | tests/test_parse.py |
| No patient value, date, ID or name reaches the model payload | tests/test_payload.py |
| Nothing is sent unless the user approved the exact payload (by SHA-256) | tests/test_summary.py, tests/test_app_logic.py |
| A model reply cannot change a status; failed replies fall back to the template | tests/test_summary.py |
| Same inputs give byte-identical outputs | tests/test_outputs.py |
| A full check writes nothing to disk and opens no network connection | tests/test_runtime_guards.py |
| The held-out set is unchanged since it was frozen | tests/test_heldout_frozen.py |
| No API key is committed; `.env` is ignored by git | tests/test_no_secrets.py |
| The app listens on 127.0.0.1 only, sends no usage statistics and has no file upload | tests/test_app_logic.py |

## Run it

Requires Python 3.13.

```
git clone https://github.com/pushkarc20/pa-requirements-checker.git
cd pa-requirements-checker
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.lock.txt
pip install -e ".[dev,app]" --no-deps
pytest
streamlit run app/streamlit_app.py
```

The app opens at http://127.0.0.1:8501. Pick a synthetic patient and an as-of date to see
the item table, the coordinator note and the JSON outputs. No API key is needed.

**Optional, experimental AI note.** The app has an off-by-default panel that shows the
exact payload, asks you to approve it, and only then calls the Anthropic API. To try it,
copy `.env.example` to `.env`, add a key from a dedicated Claude Console workspace with a
spend limit, run `set -a; source .env; set +a`, and restart the app. Never commit `.env`.

**Check a bundle from another tool.** The app only offers the bundled cases. To check a
synthetic record held somewhere else, use the command-line entry point. It runs the same
parser, engine, policy and template note, and calls no model. The bundle must carry the
synthetic-data tag.

```
python scripts/check_bundle.py RECORD.json --as-of 2026-08-01 --json
```

[care-journey](https://github.com/pushkarc20/care-journey) uses this to check one fictional
patient's record, which it shares with CareSignal and the EOB Explainer.

## Repository map

| Path | Contents |
|------|----------|
| docs/PLAN.md, docs/SPEC.md | Scope, user, requirements |
| docs/EVAL_PLAN.md, docs/EVAL_RESULTS.md, docs/results/ | Decision rules (committed first) and raw results |
| docs/DECISIONS.md | Every design decision, D-001 to D-009 |
| docs/standards-notes.md | Standards facts with sources and check dates |
| policy/ | Synthetic policy, FHIR Questionnaire, rules and approved wording |
| fixtures/patients/ | 20 dev and 10 held-out synthetic patients |
| src/pacheck/ | Parser, engine, outputs, payload, note validator, LLM client, app logic |
| app/streamlit_app.py | Local demo app |
| scripts/ | Fixture generation, held-out freeze and run, wording comparison, `check_bundle.py` for other tools |

## Limitations

- **Not DTR-conformant**: no CQL, no SMART launch, no adaptive questionnaires, and no
  CRD or PAS steps. Prior authorization being required is a fixed input.
- **One synthetic payer and one service**, with 30 handwritten synthetic patients rather
  than realistic population data.
- **Simplified matching**: exact code-system and code lists, no unit conversion.
- **Interpretations where the policy is silent** (D-004), each resolved away from Met:
  partial or invalid dates go to Needs review or do not qualify; coverage without an
  active status does not qualify; an encounter without a class is not ambulatory. A real
  payer policy would need to decide these.
- **Same author** wrote the held-out cases and the engine; independence comes from
  timing (cases frozen first), not separate authorship.
- **Wording evaluation**: one reviewer (the author), one run per model, 27 payloads. The
  validator does not catch numbers written as words.

## Standards context

Facts and check dates are in [docs/standards-notes.md](docs/standards-notes.md).

- CMS-0057-F requires impacted payers (Medicare Advantage, Medicaid and CHIP fee-for-service
  and managed care, and QHP issuers on the federal exchanges) to offer a FHIR Prior
  Authorization API, generally from January 1, 2027. Original Medicare is not an
  impacted payer.
- Da Vinci DTR 2.2.0 and CRD 2.2.1 are the current published versions as of the last check.
- CMS-0062-P (April 2026) proposes extending prior authorization requirements to drugs;
  CMS's own page still calls it proposed (checked December 11, 2026). Its standards part
  was finalized separately, as CMS-0062-F, in the FY 2027 IPPS final rule: ONC adopted
  CRD 2.2.1, DTR 2.2.0 and PAS 2.2.1, effective October 1, 2026. CMS's recommended-guides
  page for the Prior Authorization API still lists the 2.0.1 and 2.1.0 versions.

## How it was built

Built with AI assistance (Claude), with a spec, evaluation plan and decision rules
committed before each evaluation, and every step verified with tests and git history.

## License

MIT. See [LICENSE](LICENSE).
