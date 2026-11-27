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