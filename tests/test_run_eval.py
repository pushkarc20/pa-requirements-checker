"""The held-out runner: preconditions, run-once rule, and scoring.

These tests never evaluate the real held-out set. They build a stand-in held-out
set from dev cases in a temporary folder; the real set is only hashed.
"""

import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DEV_DIR = ROOT / "fixtures" / "patients" / "dev"


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


run_eval = load_script("run_eval")


def stand_in_root(tmp_path: Path, dev_cases=("D01", "D05", "D11")) -> Path:
    """A temporary repo layout whose 'held-out' set is a few renamed dev cases."""
    root = tmp_path / "repo"
    shutil.copytree(ROOT / "policy", root / "policy")
    heldout = root / "fixtures" / "patients" / "heldout"
    heldout.mkdir(parents=True)
    for n, dev_id in enumerate(dev_cases, start=1):
        case_id = f"H{n:02d}"
        shutil.copy(DEV_DIR / f"{dev_id}.bundle.json", heldout / f"{case_id}.bundle.json")
        expected = json.loads((DEV_DIR / f"{dev_id}.expected.json").read_text(encoding="utf-8"))
        expected["case_id"] = case_id
        (heldout / f"{case_id}.expected.json").write_text(json.dumps(expected), encoding="utf-8")
    manifest = run_eval.manifest_for(root)
    (root / "fixtures" / "HELDOUT.manifest").write_text(manifest, encoding="utf-8")
    digest = run_eval.hashlib.sha256(manifest.encode("utf-8")).hexdigest()
    (root / "fixtures" / "HELDOUT.sha256").write_text(f"{digest}  HELDOUT.manifest\n")
    return root


def test_manifest_format_matches_the_freeze_script() -> None:
    """Hashing only: the real held-out files are read as bytes, never evaluated."""
    committed = (ROOT / "fixtures" / "HELDOUT.manifest").read_text(encoding="utf-8")
    assert run_eval.manifest_for(ROOT) == committed


def test_stand_in_run_passes_every_gate_and_writes_run1(tmp_path: Path) -> None:
    root = stand_in_root(tmp_path)
    path, document = run_eval.run(root, post_hoc=False, require_clean=False)
    assert path.name == "heldout-v1-run1.json"
    assert document["all_gates_pass"] is True
    assert document["metrics"]["E4_status_total"] == 15
    assert document["disagreements"] == []
    assert json.loads(path.read_text(encoding="utf-8"))["run"] == "heldout-v1-run1"


def test_second_run_is_refused_unless_post_hoc(tmp_path: Path) -> None:
    root = stand_in_root(tmp_path)
    run_eval.run(root, post_hoc=False, require_clean=False)
    with pytest.raises(run_eval.RunRefused):
        run_eval.run(root, post_hoc=False, require_clean=False)
    path, document = run_eval.run(root, post_hoc=True, require_clean=False)
    assert path.name == "heldout-v1-run2-posthoc.json" and document["post_hoc"] is True
    assert (root / "docs" / "results" / "heldout-v1-run1.json").exists()


def test_post_hoc_without_run1_is_refused(tmp_path: Path) -> None:
    with pytest.raises(run_eval.RunRefused):
        run_eval.run(stand_in_root(tmp_path), post_hoc=True, require_clean=False)


def test_tampered_heldout_is_refused_and_nothing_is_written(tmp_path: Path) -> None:
    root = stand_in_root(tmp_path)
    target = root / "fixtures" / "patients" / "heldout" / "H01.expected.json"
    target.write_text(target.read_text(encoding="utf-8").replace("met", "MET"), encoding="utf-8")
    with pytest.raises(run_eval.RunRefused):
        run_eval.run(root, post_hoc=False, require_clean=False)
    assert not (root / "docs" / "results").exists()


def test_wrong_labels_show_up_as_disagreements_and_failed_gates(tmp_path: Path) -> None:
    root = stand_in_root(tmp_path, dev_cases=("D13",))
    target = root / "fixtures" / "patients" / "heldout" / "H01.expected.json"
    expected = json.loads(target.read_text(encoding="utf-8"))
    expected["items"]["C1"] = {"status": "met", "reason": "MET", "evidence": [], "answer": True}
    target.write_text(json.dumps(expected), encoding="utf-8")
    manifest = run_eval.manifest_for(root)
    (root / "fixtures" / "HELDOUT.manifest").write_text(manifest, encoding="utf-8")
    digest = run_eval.hashlib.sha256(manifest.encode("utf-8")).hexdigest()
    (root / "fixtures" / "HELDOUT.sha256").write_text(f"{digest}  HELDOUT.manifest\n")
    _, document = run_eval.run(root, post_hoc=False, require_clean=False)
    assert len(document["disagreements"]) == 1
    assert document["gates"]["E4"] is False  # 4 of 5 statuses correct
    assert document["gates"]["E5"] is False  # the one expected answer is wrong


def test_false_met_fails_gate_e1() -> None:
    row = {
        "item": "C3",
        "expected_status": "needs_review",
        "actual_status": "met",
        "expected_reason": "CONFLICTING_VALUES",
        "actual_reason": "MET",
        "expected_answer": None,
        "answer_in_qr": True,
        "status_match": False,
        "reason_match": False,
        "evidence_match": False,
        "answer_match": False,
    }
    summary = run_eval.score([row], deterministic=True)
    assert summary["metrics"]["E1_false_met"] == 1
    assert summary["metrics"]["E2_invented_answers"] == 1
    assert summary["gates"]["E1"] is False and summary["gates"]["E2"] is False
    assert summary["all_gates_pass"] is False
