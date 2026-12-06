"""DataSleuth Streamlit entry point.

Run with: streamlit run app.py
"""

from pathlib import Path

import streamlit as st

from datasleuth import __version__
from datasleuth import ui

ASSETS_DIR = Path(__file__).parent / "assets"

NAV_ITEMS = [
    ("home", "Overview", True),
    ("upload", "Upload data", False),
    ("profile", "Data profile", False),
    ("detect", "Quality issues", False),
    ("decision", "Recommendations", False),
    ("clean", "Cleaning", False),
    ("report", "Reports", False),
]

EXAMPLE_RULE = {
    "if": "a column has more than 40% missing values",
    "and": "the column is not a key identifier",
    "then": "recommend dropping the column and explain the impact",
}

FEATURES = [
    ("upload", "Smart data loading", "Import CSV and Excel files with automatic type and encoding handling."),
    ("profile", "Data profiling", "Understand every column at a glance: types, distributions and summary statistics."),
    ("detect", "Quality detection", "Spot missing values, duplicates, invalid types, inconsistent formats and outliers."),
    ("knowledge", "Expert knowledge base", "Data quality best practices captured as clear, maintainable IF-THEN rules."),
    ("inference", "Inference engine", "Applies the rules to your dataset and explains why each issue matters."),
    ("clean", "Guided cleaning & reports", "Review recommended fixes, apply the ones you approve and export a report."),
]

WORKFLOW = [
    ("upload", "Upload", "Load a CSV or Excel dataset."),
    ("profile", "Profile", "Explore structure and statistics."),
    ("detect", "Detect", "Find data quality issues."),
    ("decision", "Recommend", "Get rule-based, explained fixes."),
    ("clean", "Clean & export", "Apply fixes and export a report."),
]

st.set_page_config(page_title="DataSleuth · Data Quality Expert System", page_icon="🔍", layout="wide")

ui.load_css(ASSETS_DIR / "styles.css")
ui.sidebar(NAV_ITEMS, __version__)
ui.hero(EXAMPLE_RULE)
ui.feature_grid(FEATURES)
ui.workflow(WORKFLOW)
ui.upload_placeholder()
ui.footer(__version__)
