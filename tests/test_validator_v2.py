"""Validator v2 (D-011): headline counts, run-2 files kept apart from run 1, and the replay.

No network calls and no API key: fake clients, the dev set only, crafted replay inputs.
"""

import importlib.util
import json
import shutil
from datetime import date
from pathlib import Path

import pytest

from pacheck.engine import evaluate
from pacheck.llm.base import LLMResult
from pacheck.outputs import gap_report
from pacheck.parse import load_bundle
from pacheck.payload import build_payload, load_wording
from pacheck.rules import load_policy
from pacheck.summary import (
    VALIDATOR_VERSION,
    Note,
    NoteItem,
    attention_items,
    check_headline_counts,
    template_note,
    validate_note,
)

ROOT = Path(__file__).resolve().parents[1]
DEV_DIR = ROOT / "fixtures" / "patients" / "dev"
POLICY = load_policy()
WORDING = load_wording()


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cm = load_script("compare_models")
rv = load_script("replay_validator")


def payload_for(case_id: str):
    expected = json.loads((DEV_DIR / f"{case_id}.expected.json").read_text(encoding="utf-8"))
    record = load_bundle(DEV_DIR / f"{case_id}.bundle.json")
    result = evaluate(record, POLICY, date.fromisoformat(expected["as_of"]))
    return build_payload(gap_report(result, POLICY), POLICY, WORDING)


def note_with(payload, headline: str, action: str | None = None) -> Note:
    items = tuple(
        NoteItem(link_id=i.link_id, status=i.status, action=action or i.explanation)
        for i in attention_items(payload)
    )
    return Note(headline=headline, items=items)


# D06 has four items needing attention: C1 missing, C3 and C5 needs_review, C6 attestation.
D06 = payload_for("D06")


def test_d06_is_the_payload_these_tests_assume() -> None:
    statuses = [(i.link_id, i.status) for i in attention_items(D06)]
    assert statuses == [
        ("C1", "missing"),
        ("C3", "needs_review"),
        ("C5", "needs_review"),
        ("C6", "attestation_required"),
    ]
    assert len(D06.items) == 6


@pytest.mark.parametrize(
    "headline",
    [
        "Four of six documentation items need attention before submission.",
        "4 of 6 items need attention: one missing, two needing review, one needing attestation.",
        "Four out of the six items need attention.",
        "Four items need attention: 1 missing, 2 need review and 1 requires clinician attestation.",
        "Items C1, C3, C5 and C6 need attention before submission.",  # item IDs are not counts
        "Several items need attention before submission.",  # no count stated
        "Four items need attention, including item C6 of 6 items.",  # C6 is not "6 of 6"
        "Four items need attention: C1 missing, C3 and C5 need review, C6 attestation.",
    ],
)
def test_correct_counts_pass(headline: str) -> None:
    assert check_headline_counts(headline, D06) == []
    assert validate_note(note_with(D06, headline), D06) == []


@pytest.mark.parametrize(
    ("headline", "expected"),
    [
        ("Three of six items need attention.", "says 3 items need attention, but 4 do"),
        ("3 of 6 items need attention.", "says 3 items need attention, but 4 do"),  # digits too
        ("Four of five items need attention.", "says 5 items in total, but there are 6"),
        ("Items needing attention: four out of the five.", "says 5 items in total"),
        ("Five items need attention before submission.", "says 5 items need attention"),
        ("Four items need attention: two missing.", "says 2 missing, but the payload has 1"),
        ("Four items need attention: one needing review.", "says 1 needs_review"),
        ("Four items need attention: two require clinician attestation.", "attestation_required"),
        ("Four items need attention: one is not met.", "says 1 not_met, but the payload has 0"),
        ("Four items need attention: one unmet.", "says 1 not_met"),
        ("TWO OF SIX items need attention.", "says 2 items need attention"),  # case-insensitive
    ],
)
def test_wrong_counts_are_rejected(headline: str, expected: str) -> None:
    problems = validate_note(note_with(D06, headline), D06)
    assert any(expected in problem for problem in problems), problems


def test_counts_in_actions_are_not_checked() -> None:
    action = "Find at least one sleep study and confirm two values."
    assert validate_note(note_with(D06, "Four items need attention.", action), D06) == []


def test_template_note_passes_v2_for_every_dev_payload() -> None:
    for expected in sorted(DEV_DIR.glob("*.expected.json")):
        payload = payload_for(expected.name.split(".")[0])
        assert validate_note(template_note(payload, WORDING), payload) == []


# ---------- run 2 keeps its own files (D-011) ----------


class FakeClient:
    name = "fake"

    def __init__(self, model: str, headline: str | None = None) -> None:
        self.model, self.headline, self.calls = model, headline, 0

    def complete(self, system, user, max_tokens, json_schema=None) -> LLMResult:
        self.calls += 1
        payload = json.loads(user)
        items = [
            {"link_id": i["link_id"], "status": i["status"], "action": i["explanation"]}
            for i in payload["items"]
            if i["status"] != "met"
        ]
        headline = self.headline or f"{len(items)} items need attention."
        text = json.dumps({"headline": headline, "items": items})
        return LLMResult(text=text, model=self.model, input_tokens=900, output_tokens=120)


def prepared(tmp_path: Path):
    root = tmp_path / "repo"
    shutil.copytree(ROOT / "policy", root / "policy")
    shutil.copytree(DEV_DIR, root / "fixtures/patients/dev")
    (root / "fixtures" / "patients" / "heldout").mkdir()
    _, sha, count = cm.prepare(root)
    return root, sha, count


def fakes(cheap_headline: str | None = None) -> dict:
    return {
        cm.CHEAP: FakeClient(cm.CHEAP, cheap_headline),
        cm.STRONG: FakeClient(cm.STRONG),
    }


def test_run_2_writes_its_own_files_and_leaves_run_1_untouched(tmp_path: Path) -> None:
    root, sha, _ = prepared(tmp_path)
    results = root / "docs" / "results"
    cm.run(root, sha, clients=fakes(), require_clean=False)
    run1 = {
        name: (results / name).read_bytes() for name in ("wording-run1.json", "wording-review.md")
    }
    run_path, review_path, doc = cm.run(
        root, sha, clients=fakes(), require_clean=False, run_number=2
    )
    assert (run_path.name, review_path.name) == ("wording-run2.json", "wording-review-run2.md")
    assert doc["run"] == "wording-run2" and doc["validator"] == VALIDATOR_VERSION
    assert review_path.read_text(encoding="utf-8").startswith("# Wording hand review, run 2")
    assert {name: (results / name).read_bytes() for name in run1} == run1
    with pytest.raises(cm.Refused):
        cm.run(root, sha, clients=fakes(), require_clean=False, run_number=2)


def test_wrong_counts_lower_w1_in_run_2(tmp_path: Path) -> None:
    root, sha, _ = prepared(tmp_path)
    clients = fakes(cheap_headline="Twelve of twelve items need attention.")
    _, review_path, doc = cm.run(root, sha, clients=clients, require_clean=False, run_number=2)
    assert doc["summary"][cm.CHEAP]["W1_validator_pass_rate"] == 0.0
    assert doc["summary"][cm.CHEAP]["W3_fallback_correct"] is True
    assert cm.CHEAP not in review_path.read_text(encoding="utf-8").split("\n## ", 1)[1]


def test_decide_run_2_reads_and_writes_run_2_files(tmp_path: Path) -> None:
    root, sha, _ = prepared(tmp_path)
    _, review_path, _ = cm.run(root, sha, clients=fakes(), require_clean=False, run_number=2)
    with pytest.raises(FileNotFoundError):
        cm.decide(root)  # run 1 files do not exist here
    review_path.write_text(
        review_path.read_text(encoding="utf-8").replace("Verdict: ?", "Verdict: PASS"),
        encoding="utf-8",
    )
    path, decision = cm.decide(root, run_number=2)
    assert path.name == "wording-decision-run2.json" and decision["run"] == "wording-run2"
    assert decision["choice"] == cm.CHEAP


# ---------- replay (EVAL_PLAN section 10) ----------


def replay_inputs(notes: list[tuple[str, str, str, str]]):
    """Build run, review and payload documents from (model, case, headline, verdict) rows."""
    payloads, records, blocks = {}, [], ["# Wording hand review (EVAL_PLAN W2)", ""]
    for model, case, headline, verdict in notes:
        payload = payload_for(case)
        sha = cm.payload_sha256(payload)
        payloads[sha] = {
            "sha256": sha,
            "cases": [case],
            "payload": json.loads(payload.model_dump_json()),
        }
        note = note_with(payload, headline)
        records.append(
            {
                "model": model,
                "payload_sha256": sha,
                "cases": [case],
                "passed_validator": True,
                "note": json.loads(note.model_dump_json()),
            }
        )
        blocks += [f"## {model} · payload {sha[:8]} · {case}", "", f"Verdict: {verdict}", ""]
    run_doc = {"run": "wording-run1", "records": records}
    return run_doc, "\n".join(blocks), {"payloads": list(payloads.values())}


def test_replay_scores_v1_to_v4() -> None:
    run_doc, review, payloads = replay_inputs(
        [
            (rv.HAIKU, "D06", "Three of six items need attention.", "FAIL"),  # count failure
            (rv.SONNET, "D06", "Four of six items need attention.", "PASS"),
            (rv.HAIKU, "D18", "Two items need attention.", "FAIL"),  # added fact, counts right
        ]
    )
    doc = rv.replay(
        run_doc,
        review,
        payloads,
        count_failures={(rv.HAIKU, "D06")},
        added_fact_failures={(rv.HAIKU, "D18")},
    )
    assert doc["metrics"]["V1_count_failures_rejected"] == [1, 1]
    assert doc["metrics"]["V2_hand_passed_rejected"] == [0, 1]
    assert doc["metrics"]["V3_template_passes"] == [2, 2]
    assert doc["metrics"]["V4_added_fact_rejected"] == [0, 1]
    assert doc["all_gates_passed"] is True and doc["validator"] == VALIDATOR_VERSION


def test_replay_fails_v2_when_a_hand_passed_note_is_rejected() -> None:
    run_doc, review, payloads = replay_inputs(
        [
            (rv.HAIKU, "D06", "Three of six items need attention.", "FAIL"),
            (rv.SONNET, "D06", "Five of six items need attention.", "PASS"),
        ]
    )
    doc = rv.replay(
        run_doc, review, payloads, count_failures={(rv.HAIKU, "D06")}, added_fact_failures=set()
    )
    assert doc["gates"] == {"V1": True, "V2": False, "V3": True}
    assert doc["all_gates_passed"] is False


def test_replay_refuses_when_a_pre_registered_failure_is_missing() -> None:
    run_doc, review, payloads = replay_inputs(
        [(rv.HAIKU, "D06", "Four of six items need attention.", "PASS")]
    )
    with pytest.raises(rv.Refused):
        rv.replay(run_doc, review, payloads, count_failures={(rv.HAIKU, "D09")})


def test_replay_lists_exactly_the_pre_registered_notes() -> None:
    assert len(rv.COUNT_FAILURES) == 10
    assert rv.ADDED_FACT_FAILURES == {(rv.HAIKU, "D18"), (rv.SONNET, "D18")}
    plan = (ROOT / "docs" / "EVAL_PLAN.md").read_text(encoding="utf-8")
    assert "Haiku H02, D19, D09, D05, D04, D12, H07, D07; Sonnet D09, H08" in plan
    named = {("Haiku", c) for c in ["H02", "D19", "D09", "D05", "D04", "D12", "H07", "D07"]}
    named |= {("Sonnet", "D09"), ("Sonnet", "H08")}
    short = {rv.HAIKU: "Haiku", rv.SONNET: "Sonnet"}
    assert {(short[m], c) for m, c in rv.COUNT_FAILURES} == named
