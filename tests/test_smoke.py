"""Smoke test: the package installs and its version matches the project metadata."""

from importlib.metadata import version

import pacheck


def test_package_version_matches_metadata() -> None:
    assert pacheck.__version__ == version("pa-requirements-checker")
