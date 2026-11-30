"""Tests for the demo app's logic (Step 8, D-009). No network: the model is a fake client."""

import json
import tomllib
from datetime import date
from pathlib import Path

from pacheck import app_logic
from pacheck.llm.base import LLMResult
from pacheck.payload import load_wording, payload_sha256
from pacheck.rules import load_policy

ROOT = Path(__file__).resolve().parents[1]
POLICY = load_policy()
WORDING = load_wording()
CASES = {case.case_id: case for case in app_logic.list_cases()}


class FakeClient:
    name = "fake"

    def __init__(self, text: str = "") -> None:
        self.text, self.calls = text, []

    def complete(self, system, user, max_tokens, json_schema=None) -> LLMResult:
        self.calls.append(user)
        return LLMResult(text=self.text, model="fake-model", input_tokens=10, output_tokens=5)


def check_for(case_id: str):
    case = CASES[case_id]
    return app_logic.run_check(case, case.as_of, POLICY, WORDING)


def good_reply(check) -> str:
    items = [
        {"link_id": i.link_id, "status": i.status, "action": f"Check {i.link_id}: {i.explanation}"}
        for i in check.payload.items
        if i.status != "met"
    ]
    return json.dumps({"headline": f"{len(items)} items need attention.", "items": items})


def test_lists_all_thirty_bundled_cases_dev_first():
    cases = app_logic.list_cases()
    assert [c.case_id for c in cases] == [f"D{n:02d}" for n in range(1, 21)] + [
        f"H{n:02d}" for n in range(1, 11)
    ]
    assert all(c.bundle_path.is_file() for c in cases)


def test_statuses_match_the_expected_file_for_every_case():
    for case_id, case in CASES.items():
        expected = json.loads(
            case.bundle_path.with_name(f"{case_id}.expected.json").read_text(encoding="utf-8")
        )
        got = {item.link_id: item.status for item in check_for(case_id).result.items}
        assert got == {k: v["status"] for k, v in expected["items"].items()}, case_id


def test_table_has_one_row_per_item_with_plain_language():
    rows = app_logic.status_rows(check_for("D06"), WORDING)
    assert [r["Item"] for r in rows] == ["C1", "C2", "C3", "C4", "C5", "C6"]
    c1 = rows[0]
    assert c1["Status"] == "Missing"
    assert c1["Explanation"] == WORDING.reasons["NO_EVIDENCE"]
    assert c1["Requirement"] == WORDING.requirements["C1"]
    assert app_logic.status_rows(check_for("D01"), WORDING)[0]["Evidence"] == "Coverage/d01-cov"


def test_counts_leave_out_zero_statuses():
    counts = app_logic.status_counts(check_for("D01"))
    assert counts == {"Met": 5, "Attestation required": 1}


def test_as_of_date_changes_the_result():
    case = CASES["D01"]
    later = app_logic.run_check(case, date(2030, 1, 1), POLICY, WORDING)
    assert later.gap_report["as_of"] == "2030-01-01"
    assert later.gap_report["items"] != check_for("D01").gap_report["items"]


def test_template_note_is_the_default_and_needs_no_client():
    check = check_for("D06")
    assert [i.link_id for i in check.template.items] == ["C1", "C3", "C5", "C6"]


def test_payload_preview_is_exactly_what_is_approved():
    check = check_for("D06")
    text, sha = app_logic.payload_preview(check)
    assert sha == payload_sha256(check.payload)
    assert "Coverage/" not in text  # evidence ids are never in the payload
    assert check.case.as_of.isoformat() not in text  # nor the as-of date


def test_ai_note_sends_nothing_without_approval():
    client = FakeClient(good_reply(check_for("D06")))
    result = app_logic.ai_note(check_for("D06"), WORDING, client, approved_sha256=None)
    assert client.calls == []
    assert result.source == "template"


def test_ai_note_sends_nothing_if_the_approval_is_for_another_payload():
    other_sha = app_logic.payload_preview(check_for("D01"))[1]
    client = FakeClient(good_reply(check_for("D06")))
    result = app_logic.ai_note(check_for("D06"), WORDING, client, approved_sha256=other_sha)
    assert client.calls == []
    assert result.source == "template"


def test_ai_note_sends_exactly_the_previewed_payload_once_approved():
    check = check_for("D06")
    text, sha = app_logic.payload_preview(check)
    client = FakeClient(good_reply(check))
    result = app_logic.ai_note(check, WORDING, client, approved_sha256=sha)
    assert client.calls == [text]
    assert result.source == "model"


def test_ai_note_falls_back_when_the_reply_fails_validation():
    check = check_for("D06")
    sha = app_logic.payload_preview(check)[1]
    bad = json.dumps({"headline": "Approval is likely.", "items": []})
    result = app_logic.ai_note(check, WORDING, FakeClient(bad), approved_sha256=sha)
    assert result.source == "template"
    assert result.problems


def test_api_key_check_only_looks_at_presence(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert app_logic.api_key_present() is False
    monkeypatch.setenv("ANTHROPIC_API_KEY", "placeholder-for-test")
    assert app_logic.api_key_present() is True


def test_app_has_no_file_upload():
    source = (ROOT / "app" / "streamlit_app.py").read_text(encoding="utf-8")
    assert "file_uploader" not in source


def test_streamlit_config_is_local_only_without_usage_stats():
    config = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    assert config["server"]["address"] == "127.0.0.1"
    assert config["browser"]["gatherUsageStats"] is False
