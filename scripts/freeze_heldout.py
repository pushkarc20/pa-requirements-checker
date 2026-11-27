"""Freeze the held-out set: write a manifest of file hashes and the manifest's hash.

Run once, from the repo root:  python scripts/freeze_heldout.py
Writes fixtures/HELDOUT.manifest and fixtures/HELDOUT.sha256 (docs/EVAL_PLAN.md
section 3). Refuses to run if a freeze already exists: a changed held-out set is a
new version, recorded in docs/DECISIONS.md, never a silent re-freeze.
"""

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELDOUT_DIR = ROOT / "fixtures" / "patients" / "heldout"
MANIFEST = ROOT / "fixtures" / "HELDOUT.manifest"
HASH_FILE = ROOT / "fixtures" / "HELDOUT.sha256"


def build_manifest() -> str:
    """One line per held-out file, sorted by path: '<sha256>  <repo-relative path>'."""
    lines = []
    for path in sorted(p for p in HELDOUT_DIR.iterdir() if p.is_file()):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{digest}  {path.relative_to(ROOT).as_posix()}\n")
    return "".join(lines)


def manifest_hash(manifest: str) -> str:
    return hashlib.sha256(manifest.encode("utf-8")).hexdigest()


def main() -> None:
    if MANIFEST.exists() or HASH_FILE.exists():
        sys.exit("REFUSED: a freeze already exists. Record a new version in DECISIONS.md.")
    manifest = build_manifest()
    if not manifest:
        sys.exit("REFUSED: no held-out files found.")
    MANIFEST.write_text(manifest, encoding="utf-8")
    HASH_FILE.write_text(f"{manifest_hash(manifest)}  HELDOUT.manifest\n", encoding="utf-8")
    print(f"Frozen {manifest.count(chr(10))} files. Hash: {manifest_hash(manifest)}")


if __name__ == "__main__":
    main()
