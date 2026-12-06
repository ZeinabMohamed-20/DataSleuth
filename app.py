"""DataSleuth Streamlit entry point: page setup, shared styling and navigation.

Run with: streamlit run app.py
"""

from pathlib import Path

import streamlit as st

from datasleuth import __version__
from datasleuth import ui

ASSETS_DIR = Path(__file__).parent / "assets"

st.set_page_config(page_title="DataSleuth · Data Quality Expert System", page_icon="🔍", layout="wide")

overview = st.Page("pages/overview.py", title="Overview", default=True)
upload = st.Page("pages/upload.py", title="Upload data", url_path="upload")
profile = st.Page("pages/profile.py", title="Data profile", url_path="profile")

UPCOMING_PAGES = [
    ("Quality issues", "verified_user"),
    ("Recommendations", "explore"),
    ("Cleaning", "cleaning_services"),
    ("Reports", "description"),
]

navigation = st.navigation([overview, upload, profile], position="hidden")
ui.load_css(ASSETS_DIR / "styles.css")
ui.sidebar(
    [(overview, "Overview", "home"), (upload, "Upload data", "upload"), (profile, "Data profile", "bar_chart")],
    UPCOMING_PAGES,
    __version__,
)
navigation.run()
