"""The lock file (requirements.lock.txt) must pin every direct dependency at the same version."""

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = re.compile(r"^([A-Za-z0-9_.\-]+)==([^\s;#]+)")


def normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def pins(lines: list[str]) -> dict[str, str]:
    found = {}
    for line in lines:
        match = PIN.match(line.strip())
        if match:
            found[normalize(match.group(1))] = match.group(2)
    return found


def test_every_pyproject_pin_is_in_the_lock_at_the_same_version():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    direct = list(project["dependencies"])
    for extra in project["optional-dependencies"].values():
        direct += extra
    wanted = pins(direct)
    assert len(wanted) == len(direct), "every direct dependency must be pinned with =="
    locked = pins((ROOT / "requirements.lock.txt").read_text(encoding="utf-8").splitlines())
    for name, version in wanted.items():
        assert locked.get(name) == version, f"{name}: pyproject {version}, lock {locked.get(name)}"


def test_the_lock_pins_everything_and_leaves_out_this_project():
    lines = (ROOT / "requirements.lock.txt").read_text(encoding="utf-8").splitlines()
    entries = [line.strip() for line in lines if line.strip() and not line.startswith("#")]
    assert entries, "the lock is empty"
    assert all(PIN.match(entry) for entry in entries), "every entry must be name==version"
    assert "pa-requirements-checker" not in pins(entries)
