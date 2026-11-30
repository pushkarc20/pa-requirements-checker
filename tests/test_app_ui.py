"""Runs the Streamlit app headless with Streamlit's own test tool (no browser, no network)."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")


def run_app(monkeypatch, key: str | None = None) -> AppTest:
    if key is None:
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    else:
        monkeypatch.setenv("ANTHROPIC_API_KEY", key)
    app = AppTest.from_file(APP, default_timeout=30)
    app.run()
    assert not app.exception, app.exception
    return app


def test_app_starts_on_the_first_case_with_a_six_row_table(monkeypatch):
    app = run_app(monkeypatch)
    assert app.selectbox[0].value.case_id == "D01"
    assert len(app.dataframe) == 1
    assert len(app.dataframe[0].value) == 6


def test_choosing_another_case_updates_the_page(monkeypatch):
    app = run_app(monkeypatch)
    choice = next(c for c in app.selectbox[0].options if c.startswith("H04"))
    app.selectbox[0].set_value(choice).run()
    assert not app.exception
    assert any("H04 on" in s.value for s in app.subheader)


def test_without_a_key_the_ai_panel_cannot_send(monkeypatch):
    app = run_app(monkeypatch)
    assert any("ANTHROPIC_API_KEY is not set" in i.value for i in app.info)
    assert len(app.button) == 0


def test_with_a_key_the_send_button_stays_disabled_until_approved(monkeypatch):
    app = run_app(monkeypatch, key="placeholder-for-test")
    assert app.button[0].disabled
    app.checkbox[0].check().run()
    assert not app.exception
    assert not app.button[0].disabled
