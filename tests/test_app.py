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


def test_profile_page_without_dataset_asks_for_upload():
    at = AppTest.from_file(str(APP_PATH)).run()
    at.switch_page("pages/profile.py").run()
    assert not at.exception


def test_profile_page_with_dataset():
    from datasleuth.data_loading import load_dataset

    sample = APP_PATH.parent / "data" / "samples" / "customers_sample.csv"
    at = AppTest.from_file(str(APP_PATH))
    at.session_state["dataset"] = load_dataset(sample.read_bytes(), sample.name)
    at.run()
    at.switch_page("pages/profile.py").run()
    assert not at.exception
    assert len(at.tabs) == 5
