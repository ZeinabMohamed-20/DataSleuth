"""Upload page: load a CSV or Excel file, validate it and preview the data."""

import pandas as pd
import streamlit as st

from datasleuth import ui
from datasleuth.data_loading import (
    MAX_FILE_SIZE_MB,
    SUPPORTED_EXTENSIONS,
    DataLoadingError,
    LoadedDataset,
    get_sheet_names,
    load_dataset,
)

PREVIEW_ROWS = 10


@st.cache_data(show_spinner=False, max_entries=5)
def read_sheet_names(content: bytes, file_name: str) -> list[str]:
    return get_sheet_names(content, file_name)


@st.cache_data(show_spinner=False, max_entries=5)
def read_dataset(content: bytes, file_name: str, sheet_name: str | None) -> LoadedDataset:
    return load_dataset(content, file_name, sheet_name)


def format_size(size_bytes: int) -> str:
    if size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    return f"{size_bytes / (1024 * 1024):.1f} MB"


def show_dataset(dataset: LoadedDataset) -> None:
    rows, columns = dataset.data.shape
    details = (
        [("Worksheet", dataset.sheet_name)]
        if dataset.file_type == "Excel"
        else [("Encoding", dataset.encoding), ("Delimiter", dataset.delimiter)]
    )
    ui.stat_cards(
        [("File", dataset.file_name), ("Type", dataset.file_type), ("Size", format_size(dataset.size_bytes)),
         ("Rows", f"{rows:,}"), ("Columns", f"{columns:,}"), *details]
    )

    if dataset.issues:
        ui.notice("warning", "File loaded with structural issues to review",
                  [issue.message for issue in dataset.issues])
    else:
        ui.notice("success", "File loaded and validated. No structural issues found.")

    labels = ui.display_labels(list(dataset.data.columns))
    preview = dataset.data.head(PREVIEW_ROWS).set_axis(labels, axis=1)
    caption = f"First {min(PREVIEW_ROWS, rows)} of {rows:,} rows."
    if labels != list(dataset.data.columns):
        caption += " Blank or duplicate headers are relabelled in this table only; the data is unchanged."
    ui.section_title("Data preview", caption)
    st.dataframe(preview, width="stretch", alt=f"First {len(preview)} rows of {dataset.file_name}")

    ui.section_title("Columns", "Column names exactly as they appear in the file, with the detected data type.")
    overview = pd.DataFrame({
        "Column": labels,
        "Detected type": [ui.type_label(dataset.data.iloc[:, i]) for i in range(columns)],
        "Non-empty values": [int(dataset.data.iloc[:, i].notna().sum()) for i in range(columns)],
    })
    st.dataframe(overview, width="stretch", hide_index=True, alt="Column names and detected data types")


ui.page_header(
    "Step 1 · Data loading",
    "Upload your dataset",
    f"Upload a CSV or Excel file up to {MAX_FILE_SIZE_MB} MB. DataSleuth reads your data as-is: "
    "column names and values are never changed.",
)

uploaded = st.file_uploader(
    "Choose a CSV or Excel file",
    type=[extension.lstrip(".") for extension in SUPPORTED_EXTENSIONS],
    help="Supported formats: .csv, .xlsx, .xls",
)

if uploaded is None:
    dataset = st.session_state.get("dataset")
    if dataset is None:
        st.stop()
    st.caption(f"Showing your previously uploaded file '{dataset.file_name}'. Upload a new file to replace it.")
    show_dataset(dataset)
    st.stop()

content = uploaded.getvalue()
try:
    sheet_names = read_sheet_names(content, uploaded.name)
    sheet = st.selectbox("Worksheet", sheet_names) if len(sheet_names) > 1 else None
    with st.spinner("Reading and validating your file..."):
        dataset = read_dataset(content, uploaded.name, sheet)
except DataLoadingError as error:
    st.session_state.pop("dataset", None)
    ui.notice("error", "This file could not be loaded", [str(error)])
    st.stop()

st.session_state["dataset"] = dataset
show_dataset(dataset)
