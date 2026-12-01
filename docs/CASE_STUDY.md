# Case study: prior authorization documentation requirements checker

A product manager's view of this project. Every claim links to the file or commit that
backs it. Synthetic data only; independent of my employer ([README](../README.md)).

## 1. User and problem

- **User:** a prior authorization coordinator at an outpatient practice, preparing a
  request before it goes to the payer.
- **Job:** "Before I submit, tell me what the record already shows for each payer
  requirement, what is missing, and what I must confirm myself."
- **What goes wrong today:** requirements are checked against the chart by hand.
  Missing or stale items lead to pended requests, denials and rework
  ([PLAN](PLAN.md)).

## 2. Why now

- CMS-0057-F requires impacted payers (Medicare Advantage, Medicaid and CHIP, and QHP
  issuers on the federal exchanges) to run a Prior Authorization API, generally from
  January 1, 2027. Among other things, the API must identify documentation
  requirements ([standards notes](standards-notes.md), S1 to S3).
- HL7 Da Vinci DTR is the standard for expressing those requirements as FHIR
  Questionnaires that the provider's system pre-fills from the record (S8, S14).
- So payers will publish requirements in a machine-readable form. The provider-side
  question becomes: how do you check them against the record safely, and show a person
  what is still missing?

## 3. What I built, and what I left out

- **Built:** a checker for one synthetic payer policy (CPAP for obstructive sleep apnea,
  six items). It reads a synthetic FHIR record, decides each item's status in code, and
  produces a pre-filled QuestionnaireResponse, a gap report and a coordinator note, in a
  local app.
- **Left out on purpose:** CRD and PAS, CQL, SMART launch, real payers, hosting, and
  any free-text clinical notes ([PLAN](PLAN.md), cut list). The goal was one workflow
  done carefully, not a broad demo.

## 4. Key product decisions and trade-offs

| Decision | Why | Trade-off accepted |
|----------|-----|--------------------|
| Code decides every status; a model may only word the note | A wrong "Met" could send an incomplete request; statuses must be auditable | The model adds little; the note is the only place it could help |
| Privacy by construction: the model payload has a strict schema with no patient values, dates or names, and the user approves its exact SHA-256 before sending ([D-001](DECISIONS.md), [D-006](DECISIONS.md)) | Detection-based filters can miss things; a schema cannot carry what it does not allow | The note cannot mention specific values or dates |
| Where the policy is silent, resolve away from Met and record it before the test run ([D-004](DECISIONS.md)) | Ambiguity must never become a false approval signal | More items go to Needs review, so more human work |
| Ship the template note, not either model ([EVAL_RESULTS](EVAL_RESULTS.md)) | Both models failed the pre-committed hand-review rule | A less fluent note, in exchange for zero wrong counts |

## 5. How I measured

- The evaluation plan and decision rules were committed before any test case or engine
  code existed ([EVAL_PLAN](EVAL_PLAN.md)).
- The 10 held-out patients were written from the policy text, frozen by SHA-256 before
  the engine existed, and run once; raw results were committed unedited
  ([60cd1db](https://github.com/pushkarc20/pa-requirements-checker/commit/60cd1db)).
- For the wording layer, the order is visible in git: payloads approved
  ([c8fd171](https://github.com/pushkarc20/pa-requirements-checker/commit/c8fd171)), raw
  results committed unedited
  ([f1cbfd1](https://github.com/pushkarc20/pa-requirements-checker/commit/f1cbfd1)),
  hand-review verdicts
  ([cbac774](https://github.com/pushkarc20/pa-requirements-checker/commit/cbac774)),
  decision ([1fce10e](https://github.com/pushkarc20/pa-requirements-checker/commit/1fce10e)),
  then the LLM judge
  ([5c9fddf](https://github.com/pushkarc20/pa-requirements-checker/commit/5c9fddf)).

## 6. Results

- **Engine:** every gate passed on the single held-out run: zero false Met, 50 of 50
  statuses and 31 of 31 answers correct, byte-identical reruns. For a deterministic
  engine this is the expected result.
- **The process found the real issues:** writing the held-out cases first exposed two
  policy ambiguities ([D-003](DECISIONS.md)), and building the engine surfaced ten
  situations the policy did not address ([D-004](DECISIONS.md)), all settled before the
  held-out run. Planting deliberate bugs in the engine found two gaps in the dev cases.
- **Wording layer:** the rule was "ship a model only with zero hand-review failures".
  The cheaper model passed the automated validator on 25 of 27 notes and would have been
  chosen on that basis, but failed hand review on 9 of 25; the stronger model failed on
  3 of 26. Most failures were item counts written as words ("Four of six"), which the
  validator did not check. Decision: template-only.
- **LLM judge (reported only):** agreed with my review on 45 of 51 notes. It caught one
  failure I had missed, missed one count error and both added-fact errors, and was
  inconsistent. Useful as a screen for a reviewer, not as a gate.
- **Cost:** about $0.35 in model calls for the whole wording evaluation.

## 7. What I would do next

- **Measure what a real deployment should move**, with false Met as the guardrail
  (proposed, not measured): requests pended for missing documentation, time from order
  to submission, and the share of items answered from the record.
- **Close the wording loop:** fix the validator gap, pre-register a second run, and add
  a second human reviewer.
- **Take the D-004 list to payers:** each interpretation is a question a real policy
  should answer.
- **Test with coordinators** on synthetic cases before any real-data work.

## 8. What I learned

- Writing evaluation cases before the code was the cheapest way to find gaps in the
  requirements.
- Automated checks and an LLM judge each missed errors a person caught. For anything a
  person will act on, they support human review; they do not replace it.
- Committing the decision rule first is what made an unwelcome result (no model ships)
  credible rather than arguable.

## Interview cards

**60 seconds.** Under a CMS rule, many payers must expose prior authorization
documentation requirements through a FHIR API, generally from January 2027. I built a
provider-side checker for a coordinator: it reads a synthetic patient record, decides in
code which requirements are met, missing or need review, and pre-fills the payer's
questionnaire. I committed the evaluation rules before writing the engine; it passed
every gate, including zero false "Met". I also tested two Claude models for the note.
The cheaper one passed the automated checks, but my hand review found it got counts
wrong, so I shipped a template instead. The lesson: commit the bar first, and keep a
human in the loop where people act on the output.

**2 minutes.** Walk through the eight sections in order, one or two sentences each:
user and job; the 2027 rule; scope and cut list; the decisions table, leading with "code
decides, model only words"; the commit-first method; results, including the model that
passed automated checks but failed review and the failure I missed that the judge caught;
next steps with the false-Met guardrail; and the lesson about human review.
