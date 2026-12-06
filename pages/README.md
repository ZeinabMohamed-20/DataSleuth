# Streamlit pages

Each `.py` file here is one page of the app. `app.py` registers them with `st.navigation`, so a new file
only appears in the sidebar once it is added there.

- `overview.py` – welcome page (hero, capabilities, workflow).
- `upload.py` – upload a CSV or Excel file, validate it and preview the data.
