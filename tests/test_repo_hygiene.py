"""Repository hygiene: every text file ends with exactly one newline."""

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".md", ".py", ".toml", ".yml", ".yaml", ".json", ".txt", ".cfg"}
TEXT_NAMES = {".gitignore", ".env.example"}
SKIP_DIRS = {
    ".git",
    ".venv",
    ".vscode",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    "__pycache__",
    "build",
    "dist",
}


def text_files() -> list[Path]:
    files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.endswith(".egg-info")]
        for name in filenames:
            path = Path(dirpath) / name
            if path.suffix in TEXT_SUFFIXES or name in TEXT_NAMES:
                files.append(path)
    return sorted(files)


def test_text_files_end_with_single_newline() -> None:
    bad = []
    for path in text_files():
        data = path.read_bytes()
        if data and (not data.endswith(b"\n") or data.endswith(b"\n\n")):
            bad.append(str(path.relative_to(ROOT)))
    assert bad == [], f"Fix the final newline in: {bad}"
