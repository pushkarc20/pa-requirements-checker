"""Every patient fixture carries the synthetic-data tag (docs/SPEC.md section 11)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATIENTS_DIR = ROOT / "fixtures" / "patients"
SYNTHETIC_TAG = {
    "system": "https://github.com/pushkarc20/pa-requirements-checker/data-origin",
    "code": "synthetic",
}


def test_there_are_patient_bundles() -> None:
    assert list(PATIENTS_DIR.rglob("*.bundle.json"))


def test_every_bundle_is_tagged_synthetic() -> None:
    untagged = []
    for path in sorted(PATIENTS_DIR.rglob("*.bundle.json")):
        bundle = json.loads(path.read_text(encoding="utf-8"))
        tags = bundle.get("meta", {}).get("tag", [])
        if SYNTHETIC_TAG not in tags:
            untagged.append(str(path.relative_to(ROOT)))
    assert untagged == [], f"Missing synthetic tag: {untagged}"
