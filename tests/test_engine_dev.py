"""Engine against the dev set: every status, reason, evidence list and answer.

Dev set only. The held-out set is run once, by scripts/run_eval.py, in Step 6.
"""

import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from pacheck.engine import evaluate
from pacheck.parse import load_bundle
from pacheck.rules import load_policy

ROOT = Path(__file__).resolve().parents[1]
DEV_DIR = ROOT / "fixtures" / "patients" / "dev"
CASES = sorted(p.name.split(".")[0] for p in DEV_DIR.glob("*.expected.json"))
POLICY = load_policy()


def same_answer(actual, expected) -> bool:
    if expected is None or isinstance(expected, bool | str):
        return actual == expected and type(actual) is type(expected)
    return isinstance(actual, Decimal) and actual == Decimal(str(expected))


def test_dev_set_has_twenty_cases() -> None:
    assert len(CASES) == 20


@pytest.mark.parametrize("case_id", CASES)
def test_dev_case(case_id: str) -> None:
    expected = json.loads((DEV_DIR / f"{case_id}.expected.json").read_text(encoding="utf-8"))
    record = load_bundle(DEV_DIR / f"{case_id}.bundle.json")
    result = evaluate(record, POLICY, date.fromisoformat(expected["as_of"]))
    problems = []
    for item in result.items:
        want = expected["items"][item.link_id]
        got = {"status": item.status, "reason": item.reason, "evidence": list(item.evidence)}
        for key in ("status", "reason", "evidence"):
            if got[key] != want[key]:
                problems.append(f"{item.link_id} {key}: got {got[key]!r}, expected {want[key]!r}")
        if not same_answer(item.answer, want["answer"]):
            problems.append(
                f"{item.link_id} answer: got {item.answer!r}, expected {want['answer']!r}"
            )
    assert problems == [], "\n".join(problems)
