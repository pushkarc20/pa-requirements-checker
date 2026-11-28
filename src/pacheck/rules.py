"""Load policy/rules.yaml and policy/questionnaire.json for the engine.

The rules file is validated here so that a malformed rule fails loudly at load
time instead of producing a quiet wrong status at evaluation time.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

POLICY_DIR = Path(__file__).resolve().parents[2] / "policy"
KINDS = {"coverage", "condition", "observation_quantity", "encounter", "patient_age", "attestation"}
ANSWER_TYPES = {"boolean", "decimal", "date"}


class RulesError(ValueError):
    """policy/rules.yaml or questionnaire.json is malformed."""


@dataclass(frozen=True)
class Policy:
    policy_id: str
    policy_version: str
    questionnaire_url: str
    questionnaire_version: str
    code_systems: dict[str, str]
    ignored_statuses: frozenset[str]
    items: dict[str, dict[str, Any]]  # linkId -> rule, in questionnaire order
    item_text: dict[str, str]  # linkId -> questionnaire item text

    def system(self, alias: str) -> str:
        return self.code_systems[alias]

    def codes(self, rule: dict, key: str) -> set[tuple[str, str]]:
        """(system URL, code) pairs listed under rule[key]."""
        return {(self.system(c["system"]), c["code"]) for c in rule.get(key, [])}


def load_policy(policy_dir: Path = POLICY_DIR) -> Policy:
    rules = yaml.safe_load((policy_dir / "rules.yaml").read_text(encoding="utf-8"))
    questionnaire = json.loads((policy_dir / "questionnaire.json").read_text(encoding="utf-8"))

    q_items = {item["linkId"]: item for item in questionnaire["item"]}
    if list(rules["items"]) != list(q_items):
        raise RulesError("rules.yaml items must match questionnaire items, in order")
    if rules["questionnaire_url"] != questionnaire["url"]:
        raise RulesError("rules.yaml questionnaire_url does not match the questionnaire")
    if rules["questionnaire_version"] != questionnaire["version"]:
        raise RulesError("rules.yaml questionnaire_version does not match the questionnaire")

    systems = rules["code_systems"]
    for link_id, rule in rules["items"].items():
        if rule.get("kind") not in KINDS:
            raise RulesError(f"{link_id}: unknown kind {rule.get('kind')!r}")
        if rule.get("answer_type") not in ANSWER_TYPES:
            raise RulesError(f"{link_id}: unknown answer_type {rule.get('answer_type')!r}")
        if rule["answer_type"] != q_items[link_id]["type"]:
            raise RulesError(f"{link_id}: answer_type differs from the questionnaire")
        for value in rule.values():
            for entry in value if isinstance(value, list) else [value]:
                if isinstance(entry, dict) and "system" in entry and entry["system"] not in systems:
                    raise RulesError(f"{link_id}: undeclared code system {entry['system']!r}")
        threshold = rule.get("threshold")
        if threshold is not None and threshold.get("comparator") != ">=":
            raise RulesError(f"{link_id}: only the '>=' threshold comparator is supported")

    return Policy(
        policy_id=rules["policy_id"],
        policy_version=rules["policy_version"],
        questionnaire_url=rules["questionnaire_url"],
        questionnaire_version=rules["questionnaire_version"],
        code_systems=dict(systems),
        ignored_statuses=frozenset(rules["ignored_statuses"]),
        items=dict(rules["items"]),
        item_text={link_id: item["text"] for link_id, item in q_items.items()},
    )
