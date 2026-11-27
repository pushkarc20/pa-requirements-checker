"""The held-out set is frozen (docs/EVAL_PLAN.md section 3) and well formed."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELDOUT_DIR = ROOT / "fixtures" / "patients" / "heldout"
LINK_IDS = ["C1", "C2", "C3", "C4", "C5", "C6"]
STATUSES = {"met", "not_met", "missing", "needs_review", "attestation_required"}
NO_ANSWER = {"missing", "needs_review", "attestation_required"}


def freeze_module():
    spec = importlib.util.spec_from_file_location(
        "freeze_heldout", ROOT / "scripts" / "freeze_heldout.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_files_match_the_committed_manifest() -> None:
    freeze = freeze_module()
    committed = freeze.MANIFEST.read_text(encoding="utf-8")
    assert freeze.build_manifest() == committed, "held-out files changed since the freeze"


def test_manifest_matches_the_committed_hash() -> None:
    freeze = freeze_module()
    stored = freeze.HASH_FILE.read_text(encoding="utf-8").split()[0]
    assert freeze.manifest_hash(freeze.MANIFEST.read_text(encoding="utf-8")) == stored


def test_ten_cases_with_bundle_and_expected_files() -> None:
    names = sorted(p.name for p in HELDOUT_DIR.iterdir())
    expected = sorted(
        f"H{n:02d}.{kind}.json" for n in range(1, 11) for kind in ("bundle", "expected")
    )
    assert names == expected


def test_expected_files_are_well_formed() -> None:
    for exp_path in sorted(HELDOUT_DIR.glob("*.expected.json")):
        exp = json.loads(exp_path.read_text(encoding="utf-8"))
        bundle_path = exp_path.with_name(exp_path.name.replace(".expected.", ".bundle."))
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        ids = {f"{e['resource']['resourceType']}/{e['resource']['id']}" for e in bundle["entry"]}
        assert list(exp["items"]) == LINK_IDS, exp_path.name
        for link_id, item in exp["items"].items():
            where = (exp_path.name, link_id)
            assert item["status"] in STATUSES, where
            assert item["evidence"] == sorted(item["evidence"]), where
            assert set(item["evidence"]) <= ids, where
            if item["status"] in NO_ANSWER:
                assert item["answer"] is None, where
        assert exp["items"]["C6"]["status"] == "attestation_required", exp_path.name
