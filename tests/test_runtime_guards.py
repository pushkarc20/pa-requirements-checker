"""Runtime guards (SPEC 11): a full check writes nothing to disk and opens no network connection.

Python's audit hooks report every file open and socket connection made by any code, including
libraries. The hook records events only while a check is running, after a warm-up run so that
first-import side effects (such as bytecode caches) are not counted.
"""

import os
import sys
from contextlib import contextmanager

from pacheck import app_logic
from pacheck.outputs import to_json
from pacheck.payload import load_wording
from pacheck.rules import load_policy
from pacheck.summary import render_note

POLICY = load_policy()
WORDING = load_wording()
_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC
_state = {"active": False, "events": []}


def _hook(event: str, args: tuple) -> None:
    if not _state["active"]:
        return
    if event == "open":
        path, mode, flags = args
        writing = any(c in mode for c in "wax+") if mode else bool((flags or 0) & _WRITE_FLAGS)
        if writing:
            _state["events"].append(("write", str(path)))
    elif event in ("socket.connect", "socket.getaddrinfo"):
        _state["events"].append((event, str(args[1:])))


sys.addaudithook(_hook)


@contextmanager
def watching():
    _state["events"] = []
    _state["active"] = True
    try:
        yield _state["events"]
    finally:
        _state["active"] = False


def full_check(case) -> None:
    """Everything the app does for a case without a model: check, outputs, note, preview."""
    check = app_logic.run_check(case, case.as_of, POLICY, WORDING)
    to_json(check.questionnaire_response)
    to_json(check.gap_report)
    render_note(check.template)
    app_logic.payload_preview(check)
    app_logic.ai_note(check, WORDING, client=None, approved_sha256=None)


def test_the_guard_itself_sees_writes(tmp_path):
    with watching() as events:
        (tmp_path / "probe.txt").write_text("x", encoding="utf-8")
    assert events and events[0][0] == "write"


def test_a_full_check_of_every_case_writes_nothing_and_opens_no_connection():
    cases = app_logic.list_cases()
    full_check(cases[0])  # warm-up: lazy imports happen outside the watched block
    with watching() as events:
        for case in cases:
            full_check(case)
    assert events == []
