"""The wording comparison script, with fake model clients and the dev set only.

No network calls and no API key. The held-out folder is left empty in the temporary
copy, so these tests never evaluate the held-out set.
"""

import importlib.util
import json
import shutil
from pathlib import Path

import pytest

from pacheck.llm.base import LLMResult

ROOT = Path(__file__).resolve().parents[1]


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cm = load_script("compare_models")


class FakeClient:
    """Words each payload correctly, or adds a banned phrase when `bad` is set."""

    name = "fake"

    def __init__(self, model: str, bad: bool = False) -> None:
        self.model, self.bad, self.calls = model, bad, 0

    def complete(self, system, user, max_tokens, json_schema=None) -> LLMResult:
        self.calls += 1
        payload = json.loads(user)
        items = [
            {"link_id": i["link_id"], "status": i["status"], "action": i["explanation"]}
            for i in payload["items"]
            if i["status"] != "met"
        ]
        headline = "This will be approved." if self.bad else f"{len(items)} items need attention."
        text = json.dumps({"headline": headline, "items": items})
        return LLMResult(text=text, model=self.model, input_tokens=900, output_tokens=120)


def stand_in_root(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    shutil.copytree(ROOT / "policy", root / "policy")
    shutil.copytree(ROOT / "fixtures" / "patients" / "dev", root / "fixtures/patients/dev")
    (root / "fixtures" / "patients" / "heldout").mkdir()
    return root


def prepared(tmp_path: Path):
    root = stand_in_root(tmp_path)
    _, sha, count = cm.prepare(root)
    return root, sha, count


def fakes(bad_cheap: bool = False) -> dict:
    return {cm.CHEAP: FakeClient(cm.CHEAP, bad=bad_cheap), cm.STRONG: FakeClient(cm.STRONG)}


def fill_verdicts(review_path: Path, model: str, verdict: str) -> None:
    blocks = review_path.read_text(encoding="utf-8").split("\n## ")
    out = [blocks[0]]
    for block in blocks[1:]:
        if block.startswith(model + " "):
            block = block.replace("Verdict: ?", f"Verdict: {verdict}")
        out.append(block)
    review_path.write_text("\n## ".join(out), encoding="utf-8")


# ---------- prepare ----------


def test_prepare_writes_unique_payloads_once(tmp_path: Path) -> None:
    root, sha, count = prepared(tmp_path)
    doc = json.loads((root / "docs/results/wording-payloads.json").read_text(encoding="utf-8"))
    assert count == len(doc["payloads"]) and len(sha) == 64
    assert sum(len(e["cases"]) for e in doc["payloads"]) == 20  # every dev case is covered
    with pytest.raises(cm.Refused):
        cm.prepare(root)


# ---------- run ----------


def test_run_refuses_a_wrong_approval_and_sends_nothing(tmp_path: Path) -> None:
    root, _, _ = prepared(tmp_path)
    clients = fakes()
    with pytest.raises(cm.Refused):
        cm.run(root, "0" * 64, clients=clients, require_clean=False)
    assert all(c.calls == 0 for c in clients.values())
    assert not (root / "docs/results/wording-run1.json").exists()


def test_run_refuses_an_edited_payload_file(tmp_path: Path) -> None:
    root, _, _ = prepared(tmp_path)
    path = root / "docs/results/wording-payloads.json"
    edited = path.read_text(encoding="utf-8").replace("not_met", "met", 1)
    path.write_text(edited, encoding="utf-8")
    with pytest.raises(cm.Refused):
        cm.run(root, cm.sha256_text(edited), clients=fakes(), require_clean=False)


def test_run_sends_each_payload_once_per_model_and_summarizes(tmp_path: Path) -> None:
    root, sha, count = prepared(tmp_path)
    clients = fakes()
    _, review_path, doc = cm.run(root, sha, clients=clients, require_clean=False)
    assert [c.calls for c in clients.values()] == [count, count]
    for model in cm.MODELS:
        summary = doc["summary"][model]
        assert summary["W1_validator_pass_rate"] == 1.0 and summary["W3_fallback_correct"]
        assert summary["W4_total_cost_usd"] > 0
    assert review_path.read_text(encoding="utf-8").count("Verdict: ?") == 2 * count
    with pytest.raises(cm.Refused):
        cm.run(root, sha, clients=fakes(), require_clean=False)


def test_validator_failures_lower_w1_and_are_not_sent_for_review(tmp_path: Path) -> None:
    root, sha, count = prepared(tmp_path)
    _, review_path, doc = cm.run(root, sha, clients=fakes(bad_cheap=True), require_clean=False)
    assert doc["summary"][cm.CHEAP]["W1_validator_pass_rate"] == 0.0
    assert doc["summary"][cm.CHEAP]["W3_fallback_correct"] is True
    assert cm.CHEAP not in review_path.read_text(encoding="utf-8").split("\n## ", 1)[1]


# ---------- decide ----------


def test_decide_needs_haiku_review_then_picks_haiku(tmp_path: Path) -> None:
    root, sha, _ = prepared(tmp_path)
    _, review_path, _ = cm.run(root, sha, clients=fakes(), require_clean=False)
    with pytest.raises(cm.Refused):
        cm.decide(root)
    fill_verdicts(review_path, cm.CHEAP, "PASS")
    _, decision = cm.decide(root)
    assert decision["choice"] == cm.CHEAP
    assert decision["W2_hand_review"][cm.STRONG]["reviewed"] == 0  # not needed (D-007)


def summary(w1_cheap: float, w1_strong: float) -> dict:
    return {
        cm.CHEAP: {"W1_validator_pass_rate": w1_cheap},
        cm.STRONG: {"W1_validator_pass_rate": w1_strong},
    }


@pytest.mark.parametrize(
    ("w1", "verdicts", "choice"),
    [
        ((0.95, 1.0), {cm.CHEAP: ["PASS"], cm.STRONG: ["?"]}, cm.CHEAP),
        ((0.94, 1.0), {cm.CHEAP: ["PASS"], cm.STRONG: ["PASS"]}, cm.STRONG),  # > 5 points
        ((0.85, 1.0), {cm.CHEAP: ["PASS"], cm.STRONG: ["PASS"]}, cm.STRONG),  # below 0.90
        ((1.0, 1.0), {cm.CHEAP: ["FAIL"], cm.STRONG: ["PASS"]}, cm.STRONG),  # W2 failure
        ((1.0, 1.0), {cm.CHEAP: ["FAIL"], cm.STRONG: ["FAIL"]}, "template-only"),
        ((1.0, 0.80), {cm.CHEAP: ["FAIL"], cm.STRONG: ["PASS"]}, "template-only"),
    ],
)
def test_model_choice_rule(w1, verdicts, choice) -> None:
    assert cm.choose_model(summary(*w1), verdicts)["choice"] == choice


def test_sonnet_review_is_required_when_haiku_does_not_qualify() -> None:
    with pytest.raises(cm.Refused):
        cm.choose_model(summary(1.0, 1.0), {cm.CHEAP: ["FAIL"], cm.STRONG: ["?"]})
