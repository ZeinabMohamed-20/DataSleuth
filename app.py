"""DataSleuth Streamlit entry point.

Run with: streamlit run app.py
"""

import streamlit as st

from datasleuth import __version__

st.set_page_config(page_title="DataSleuth", page_icon="🔍", layout="wide")

st.title("🔍 DataSleuth")
st.subheader("Intelligent Data Quality Expert System")

st.write(
    "DataSleuth will help you upload a dataset, detect data quality problems, "
    "and get expert-system recommendations on how to fix them."
)

st.info("Phase 1: project foundation. Analysis features will be added in later phases.")

st.markdown(
    """
    **Planned workflow**
    1. Load a CSV or Excel dataset
    2. Profile the data
    3. Detect data quality issues
    4. Get rule-based recommendations from the expert system
    5. Clean the data and export a report
    """
)

st.sidebar.caption(f"DataSleuth v{__version__}")
