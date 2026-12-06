"""Smoke test that the Streamlit app renders without errors."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parent.parent / "app.py"


def test_app_runs_without_errors():
    at = AppTest.from_file(str(APP_PATH)).run()
    assert not at.exception
