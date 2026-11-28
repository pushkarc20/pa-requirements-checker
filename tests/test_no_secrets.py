"""No file that git could commit contains something shaped like an Anthropic API key.

Scans tracked files plus untracked files that are not git-ignored, so a key pasted into
.env.example (or anywhere else) fails the tests before it can be committed. The real
key lives only in .env, which .gitignore excludes.
"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEY_SHAPE = re.compile(rb"sk-ant-[A-Za-z0-9_\-]{8,}")


def committable_files() -> list[Path]:
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=ROOT,
        capture_output=True,
        check=True,
    )
    return [ROOT / name for name in out.stdout.decode("utf-8").split("\0") if name]


def test_env_file_is_ignored_by_git() -> None:
    result = subprocess.run(["git", "check-ignore", "-q", ".env"], cwd=ROOT)
    assert result.returncode == 0, ".env must be listed in .gitignore"


def test_no_committable_file_contains_an_api_key() -> None:
    offenders = [
        str(path.relative_to(ROOT))
        for path in committable_files()
        if path.is_file() and KEY_SHAPE.search(path.read_bytes())
    ]
    assert offenders == [], f"Remove the API key from: {offenders} (and rotate it)"
