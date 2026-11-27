"""Patch 2c: add PyYAML to project dependencies. All-or-nothing."""

import sys
from pathlib import Path

ROOT = Path.cwd()
PYPROJECT = ROOT / "pyproject.toml"
if ROOT.name != "pa-requirements-checker" or not PYPROJECT.exists():
    sys.exit("ERROR: run this from the pa-requirements-checker repo root. Nothing written.")

OLD = "dependencies = []\n"
NEW = 'dependencies = [\n    "pyyaml==6.0.4",\n]\n'

text = PYPROJECT.read_text(encoding="utf-8")
count = text.count(OLD)
if count != 1:
    sys.exit(f"PATCH NOT APPLIED: expected 1 match for {OLD!r}, found {count}. Nothing written.")

PYPROJECT.write_text(text.replace(OLD, NEW), encoding="utf-8")
print("Patch applied: pyproject.toml")
