"""Consistency checks between policy/policy.md, questionnaire.json and rules.yaml."""

import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
POLICY_DIR = ROOT / "policy"
EXPECTED_LINK_IDS = ["C1", "C2", "C3", "C4", "C5", "C6"]
GLOBAL_REASONS = {
    "MET",
    "NO_EVIDENCE",
    "ATTESTATION_ONLY",
    "CONFLICTING_VALUES",
    "OUTSIDE_LOOKBACK",
}


def load_questionnaire() -> dict:
    return json.loads((POLICY_DIR / "questionnaire.json").read_text(encoding="utf-8"))


def load_rules() -> dict:
    return yaml.safe_load((POLICY_DIR / "rules.yaml").read_text(encoding="utf-8"))


def policy_text() -> str:
    return (POLICY_DIR / "policy.md").read_text(encoding="utf-8")


def normalized(text: str) -> str:
    return " ".join(text.split())


def policy_reason_codes() -> set[str]:
    section = policy_text().split("## 6. Reason codes", 1)[1].split("## 7.", 1)[0]
    return set(re.findall(r"\b[A-Z][A-Z0-9_]+\b", section))


def test_questionnaire_has_expected_items() -> None:
    questionnaire = load_questionnaire()
    assert questionnaire["resourceType"] == "Questionnaire"
    assert [item["linkId"] for item in questionnaire["item"]] == EXPECTED_LINK_IDS


def test_rules_cover_exactly_the_questionnaire_items() -> None:
    assert list(load_rules()["items"]) == EXPECTED_LINK_IDS


def test_rules_point_at_this_questionnaire() -> None:
    questionnaire, rules = load_questionnaire(), load_rules()
    assert rules["questionnaire_url"] == questionnaire["url"]
    assert rules["questionnaire_version"] == questionnaire["version"]


def test_answer_types_match() -> None:
    q_types = {item["linkId"]: item["type"] for item in load_questionnaire()["item"]}
    r_types = {link_id: rule["answer_type"] for link_id, rule in load_rules()["items"].items()}
    assert q_types == r_types


def test_item_text_matches_policy_wording() -> None:
    policy = normalized(policy_text())
    for item in load_questionnaire()["item"]:
        assert item["text"] in policy, item["linkId"]


def test_reason_codes_are_defined_in_policy() -> None:
    defined = policy_reason_codes()
    used = set(GLOBAL_REASONS)
    for rule in load_rules()["items"].values():
        used |= set(rule["not_met_reason_order"]) | set(rule["review_reason_order"])
    assert used <= defined, sorted(used - defined)


def test_conflict_check_only_on_c3() -> None:
    """D-002: the conflict check is enabled for C3 only."""
    enabled = [k for k, rule in load_rules()["items"].items() if rule["conflict_check"]]
    assert enabled == ["C3"]


def test_c6_is_attestation_only() -> None:
    assert load_rules()["items"]["C6"]["kind"] == "attestation"


def test_device_ahi_code_is_not_relevant_for_c3() -> None:
    """LOINC 69990-0 is PAP device data, not a diagnostic sleep study."""
    c3 = load_rules()["items"]["C3"]
    listed = {entry["code"] for entry in c3["qualifying_codes"] + c3["nonstandard_codes"]}
    assert "69990-0" not in listed


def test_code_references_use_declared_systems_and_string_codes() -> None:
    rules = load_rules()
    systems = rules["code_systems"]
    for link_id, rule in rules["items"].items():
        for key, value in rule.items():
            entries = value if isinstance(value, list) else [value]
            for entry in entries:
                if isinstance(entry, dict) and "system" in entry:
                    assert entry["system"] in systems, (link_id, key)
                    code = entry.get("code", entry.get("value"))
                    assert isinstance(code, str), (link_id, key)


def test_rules_policy_version_matches_policy_document() -> None:
    match = re.search(r"Version: (\d+\.\d+\.\d+)", policy_text())
    assert match is not None
    assert load_rules()["policy_version"] == match.group(1)
