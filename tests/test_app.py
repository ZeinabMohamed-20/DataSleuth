"""Smoke tests that the Streamlit pages render without errors."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parent.parent / "app.py"


def test_overview_page_runs_without_errors():
    at = AppTest.from_file(str(APP_PATH)).run()
    assert not at.exception


def test_upload_page_runs_without_errors():
    at = AppTest.from_file(str(APP_PATH)).run()
    at.switch_page("pages/upload.py").run()
    assert not at.exception
