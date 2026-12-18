"""scripts/check_bundle.py: the integration entry point gives the same answer as the engine."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_bundle.py"
CASE = ROOT / "fixtures" / "patients" / "dev" / "D01.bundle.json"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


def test_json_output_matches_expected_statuses():
    expected = json.loads(CASE.with_name("D01.expected.json").read_text())
    out = run(str(CASE), "--as-of", expected["as_of"], "--json")
    assert out.returncode == 0, out.stderr
    data = json.loads(out.stdout)
    statuses = {i["link_id"]: i["status"] for i in data["gap_report"]["items"]}
    assert statuses == {k: v["status"] for k, v in expected["items"].items()}
    assert data["questionnaire_response"]["status"] == "in-progress"
    assert data["note"]["headline"]


def test_untagged_bundle_is_rejected(tmp_path):
    bundle = json.loads(CASE.read_text())
    bundle["meta"]["tag"] = []
    path = tmp_path / "untagged.json"
    path.write_text(json.dumps(bundle))
    out = run(str(path), "--as-of", "2026-03-01")
    assert out.returncode == 2 and "synthetic" in out.stderr
