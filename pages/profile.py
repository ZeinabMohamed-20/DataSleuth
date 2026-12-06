"""Data profile page: automatic statistics for the dataset loaded on the Upload page."""

import pandas as pd
import streamlit as st

from datasleuth import ui
from datasleuth.profiling import profile_dataset

DECIMAL = st.column_config.NumberColumn(format="%.2f")
PERCENT = st.column_config.ProgressColumn(format="%.1f%%", min_value=0, max_value=100)


def table(rows: list[dict], alt: str, config: dict | None = None) -> None:
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True, column_config=config, alt=alt)


def none_found(kind: str) -> None:
    st.caption(f"No {kind} columns were detected in this dataset.")


ui.page_header(
    "Step 2 · Data profiling",
    "Data profile",
    "Automatic statistics for every column of your dataset. The data is only read, never changed.",
)

dataset = st.session_state.get("dataset")
if dataset is None:
    ui.notice("warning", "No dataset loaded yet", ["Upload a CSV or Excel file first, then come back here."])
    st.page_link("pages/upload.py", label="Go to Upload data", icon=":material/upload:")
    st.stop()

if st.session_state.get("profile_source") is not dataset:
    with st.spinner("Profiling your dataset..."):
        st.session_state["profile"] = profile_dataset(dataset.data, dataset.size_bytes)
    st.session_state["profile_source"] = dataset
profile = st.session_state["profile"]
overview = profile.overview
labels = ui.display_labels(list(dataset.data.columns))

st.caption(f"Profiling '{dataset.file_name}'" + (f", worksheet '{dataset.sheet_name}'." if dataset.sheet_name else "."))
ui.stat_cards([
    ("Rows", f"{overview.rows:,}"),
    ("Columns", f"{overview.columns:,}"),
    ("Completeness", f"{overview.completeness_pct:.1f}%"),
    ("Missing cells", f"{overview.missing_cells:,}"),
    ("Duplicate rows", f"{overview.duplicate_rows:,} ({overview.duplicate_rows_pct:.1f}%)"),
    ("Memory / file size", ui.format_size(overview.memory_bytes) + " / "
     + (ui.format_size(overview.file_size_bytes) if overview.file_size_bytes else "n/a")),
])

def format_date(value) -> str:
    if value is None:
        return ""
    return value.strftime("%Y-%m-%d") if value == value.normalize() else str(value)


columns_tab, numeric_tab, categorical_tab, datetime_tab, text_tab = st.tabs([
    "Columns",
    f"Numerical ({len(profile.numeric)})",
    f"Categorical ({len(profile.categorical)})",
    f"Date/time ({len(profile.datetime)})",
    f"Text ({len(profile.text)})",
])

with columns_tab:
    ui.section_title("Column overview", "Stored type is how pandas read the column; detected type is how DataSleuth profiles it.")
    table(
        [{
            "Column": labels[c.position], "Stored type": c.dtype, "Detected type": c.kind_label,
            "Missing": c.missing, "Missing %": c.missing_pct, "Unique": c.unique, "Unique %": c.unique_pct,
        } for c in profile.columns],
        "Column names, types, missing values and unique values",
        {"Missing %": PERCENT, "Unique %": PERCENT},
    )

with numeric_tab:
    if not profile.numeric:
        none_found("numerical")
    else:
        invalid = [f"{labels[p.position]}: {p.invalid:,} value(s) are not valid numbers" for p in profile.numeric if p.invalid]
        if invalid:
            ui.notice("warning", "Some values could not be read as numbers", invalid)
        ui.section_title("Central tendency and spread", "Mode is empty when no value repeats.")
        table(
            [{
                "Column": labels[p.position], "Values": p.count, "Missing": p.missing, "Invalid": p.invalid,
                "Mean": p.mean, "Median": p.median, "Mode": p.mode, "Std dev": p.std, "Variance": p.variance,
                "Min": p.minimum, "Max": p.maximum, "Range": p.range, "Skewness": p.skewness,
            } for p in profile.numeric],
            "Mean, median, mode, spread and skewness of numerical columns",
            {name: DECIMAL for name in ("Mean", "Median", "Mode", "Std dev", "Variance", "Min", "Max", "Range", "Skewness")},
        )
        ui.section_title(
            "Quartiles and outliers",
            "Outliers are values below Q1 − 1.5 × IQR or above Q3 + 1.5 × IQR. At least 4 values are needed.",
        )
        table(
            [{
                "Column": labels[p.position], "Q1": p.q1, "Q2": p.q2, "Q3": p.q3, "IQR": p.iqr,
                "Lower bound": p.lower_bound, "Upper bound": p.upper_bound,
                "Outliers": p.outliers, "Outliers %": p.outliers_pct,
            } for p in profile.numeric],
            "Quartiles, IQR bounds and outlier counts of numerical columns",
            {**{name: DECIMAL for name in ("Q1", "Q2", "Q3", "IQR", "Lower bound", "Upper bound")}, "Outliers %": PERCENT},
        )

with categorical_tab:
    if not profile.categorical:
        none_found("categorical")
    else:
        ui.section_title("Category summary", "Cardinality is the share of non-missing values that are unique.")
        table(
            [{
                "Column": labels[p.position], "Values": p.count, "Missing": p.missing, "Unique": p.unique,
                "Cardinality %": p.cardinality_pct, "Most frequent": str(p.most_frequent),
                "Frequency": p.most_frequent_count, "Empty strings": p.empty_strings,
                "Whitespace only": p.whitespace_only,
            } for p in profile.categorical],
            "Unique values, most frequent value and blank values of categorical columns",
            {"Cardinality %": PERCENT},
        )
        ui.section_title("Top values", "The 10 most frequent values of the selected column.")
        options = {labels[p.position]: p for p in profile.categorical}
        selected = options[st.selectbox("Categorical column", list(options), key="profile_category")]
        table(
            [{"Value": str(value), "Count": count, "Share %": share} for value, count, share in selected.top_values],
            f"Most frequent values of {labels[selected.position]}",
            {"Share %": PERCENT},
        )
        if selected.other_values:
            st.caption(f"{selected.other_values:,} less frequent values are not shown.")

with datetime_tab:
    if not profile.datetime:
        none_found("date/time")
    else:
        ui.section_title("Date ranges", "Dates are parsed for analysis only; the original values are not converted.")
        table(
            [{
                "Column": labels[p.position], "Valid dates": p.count, "Missing": p.missing, "Invalid": p.invalid,
                "Earliest": format_date(p.earliest), "Latest": format_date(p.latest), "Range (days)": p.range_days,
                "Most frequent year": str(p.most_frequent_year or ""), "Most frequent month": p.most_frequent_month,
            } for p in profile.datetime],
            "Earliest, latest and most frequent dates of date/time columns",
        )

with text_tab:
    if not profile.text:
        none_found("text")
    else:
        ui.section_title("Text statistics", "Lengths and word counts ignore missing and blank values.")
        table(
            [{
                "Column": labels[p.position], "Values": p.count, "Missing": p.missing, "Unique": p.unique,
                "Unique %": p.unique_pct, "Avg length": p.avg_length, "Min length": p.min_length,
                "Max length": p.max_length, "Avg words": p.avg_words, "Empty strings": p.empty_strings,
                "Whitespace only": p.whitespace_only,
            } for p in profile.text],
            "Length and word statistics of text columns",
            {"Unique %": PERCENT},
        )
