"""QuestionnaireResponse, gap report, determinism, the as-of date, and rules loading."""

import json
import shutil
from datetime import date, datetime
from pathlib import Path

import pytest
import yaml

from pacheck.engine import evaluate
from pacheck.outputs import INFORMATION_ORIGIN, gap_report, questionnaire_response, to_json
from pacheck.parse import load_bundle
from pacheck.rules import POLICY_DIR, RulesError, load_policy

ROOT = Path(__file__).resolve().parents[1]
DEV_DIR = ROOT / "fixtures" / "patients" / "dev"
CASES = sorted(p.name.split(".")[0] for p in DEV_DIR.glob("*.expected.json"))
POLICY = load_policy()
ANSWERABLE = {"met", "not_met"}


def run(case_id: str, as_of: date | None = None):
    expected = json.loads((DEV_DIR / f"{case_id}.expected.json").read_text(encoding="utf-8"))
    record = load_bundle(DEV_DIR / f"{case_id}.bundle.json")
    return evaluate(record, POLICY, as_of or date.fromisoformat(expected["as_of"]))


# ---------- QuestionnaireResponse ----------


def test_questionnaire_response_shape() -> None:
    qr = questionnaire_response(run("D01"), POLICY)
    assert qr["resourceType"] == "QuestionnaireResponse"
    assert qr["status"] == "in-progress"
    assert qr["questionnaire"] == f"{POLICY.questionnaire_url}|{POLICY.questionnaire_version}"
    assert [i["linkId"] for i in qr["item"]] == ["C1", "C2", "C3", "C4", "C5", "C6"]
    answers = {i["linkId"]: i["answer"][0] for i in qr["item"] if "answer" in i}
    assert answers["C1"]["valueBoolean"] is True
    assert answers["C3"]["valueDecimal"] == 31.5
    assert answers["C4"]["valueDate"] == "2026-02-02"


def test_every_answer_is_marked_auto_client_without_author() -> None:
    """DTR information-origin; invariant dtrx-1 forbids an author for auto-client."""
    for case_id in CASES:
        for entry in questionnaire_response(run(case_id), POLICY)["item"]:
            for answer in entry.get("answer", []):
                (ext,) = answer["extension"]
                assert ext["url"] == INFORMATION_ORIGIN
                assert ext["extension"] == [{"url": "source", "valueCode": "auto-client"}]


def test_no_invented_answers() -> None:
    """EVAL_PLAN E2: no answer for Needs review, Missing or Attestation required."""
    for case_id in CASES:
        result = run(case_id)
        qr = questionnaire_response(result, POLICY)
        status = {item.link_id: item.status for item in result.items}
        for entry in qr["item"]:
            if "answer" in entry:
                assert status[entry["linkId"]] in ANSWERABLE, (case_id, entry["linkId"])


def test_attestation_is_never_answered() -> None:
    for case_id in CASES:
        qr = questionnaire_response(run(case_id), POLICY)
        c6 = next(i for i in qr["item"] if i["linkId"] == "C6")
        assert "answer" not in c6, case_id


def test_whole_number_decimals_serialize_as_integers() -> None:
    qr = questionnaire_response(run("D09"), POLICY)
    c3 = next(i for i in qr["item"] if i["linkId"] == "C3")
    assert c3["answer"][0]["valueDecimal"] == 15
    assert '"valueDecimal": 15,' in to_json(qr)


# ---------- gap report ----------


def test_gap_report_counts_and_items() -> None:
    report = gap_report(run("D05"), POLICY)
    assert sum(report["summary"].values()) == 6
    assert report["summary"]["needs_review"] == 3
    assert report["policy"] == "SHP-PA-CPAP-001 v0.1.1"
    c2 = next(i for i in report["items"] if i["link_id"] == "C2")
    assert c2["reason"] == "UNEXPECTED_CODE_SYSTEM"
    assert c2["evidence"] == ["Condition/d05-osa", "Condition/d05-osa-local"]


# ---------- determinism and the as-of date ----------


def test_outputs_are_byte_identical_across_runs() -> None:
    """EVAL_PLAN E6."""
    for case_id in CASES:
        first, second = run(case_id), run(case_id)
        assert to_json(questionnaire_response(first, POLICY)) == to_json(
            questionnaire_response(second, POLICY)
        )
        assert to_json(gap_report(first, POLICY)) == to_json(gap_report(second, POLICY))


def test_results_follow_the_as_of_date_not_the_clock() -> None:
    on_the_day = {i.link_id: i.status for i in run("D20").items}
    day_after = {i.link_id: i.status for i in run("D20", date(2026, 7, 1)).items}
    assert on_the_day["C1"] == "met" and day_after["C1"] == "not_met"  # coverage ended
    assert day_after["C3"] == "needs_review"  # the AHI is now 366 days old


def test_source_never_reads_the_clock() -> None:
    for path in sorted((ROOT / "src" / "pacheck").glob("*.py")):
        source = path.read_text(encoding="utf-8")
        for forbidden in ("today(", "now(", "utcnow(", "time.time(", "import time"):
            assert forbidden not in source, f"{path.name} contains {forbidden!r}"


def test_as_of_must_be_a_calendar_date() -> None:
    record = load_bundle(DEV_DIR / "D01.bundle.json")
    with pytest.raises(TypeError):
        evaluate(record, POLICY, datetime(2026, 3, 20, 12, 0))
    with pytest.raises(TypeError):
        evaluate(record, POLICY, "2026-03-20")


# ---------- rules loading ----------


def tampered_policy_dir(tmp_path: Path, change) -> Path:
    target = tmp_path / "policy"
    shutil.copytree(POLICY_DIR, target)
    rules = yaml.safe_load((target / "rules.yaml").read_text(encoding="utf-8"))
    change(rules)
    (target / "rules.yaml").write_text(yaml.safe_dump(rules, sort_keys=False), encoding="utf-8")
    return target


@pytest.mark.parametrize(
    "change",
    [
        lambda r: r["items"]["C1"].update(kind="mystery"),
        lambda r: r["items"]["C3"]["threshold"].update(comparator=">"),
        lambda r: r["items"]["C2"]["qualifying_codes"][0].update(system="undeclared"),
        lambda r: r["items"]["C4"].update(answer_type="boolean"),
        lambda r: r.update(questionnaire_version="9.9.9"),
        lambda r: r["items"].pop("C6"),
    ],
    ids=["unknown-kind", "bad-comparator", "undeclared-system", "type-mismatch", "version", "item"],
)
def test_malformed_rules_fail_at_load_time(tmp_path: Path, change) -> None:
    with pytest.raises(RulesError):
        load_policy(tampered_policy_dir(tmp_path, change))
