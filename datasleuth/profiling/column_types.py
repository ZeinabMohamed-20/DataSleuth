"""Detect what kind of data each column holds, without changing the data.

Kinds: numeric, categorical, datetime, text, empty.
"""

import warnings

import pandas as pd

NUMERIC = "numeric"
CATEGORICAL = "categorical"
DATETIME = "datetime"
TEXT = "text"
EMPTY = "empty"

KIND_LABELS = {
    NUMERIC: "Numerical",
    CATEGORICAL: "Categorical",
    DATETIME: "Date/time",
    TEXT: "Text",
    EMPTY: "Empty",
}

# Share of non-empty values that must parse for a text column to count as numbers or dates.
PARSE_THRESHOLD = 0.8
# Values sampled when guessing whether a text column holds dates.
DATE_SAMPLE_SIZE = 500
# Free text: several words per value, or long values that rarely repeat (e.g. emails, comments).
TEXT_MIN_AVG_WORDS = 3
TEXT_MIN_AVG_LENGTH = 20
TEXT_MIN_UNIQUE_RATIO = 0.5


def non_blank(series: pd.Series) -> pd.Series:
    """Values that are not missing and not empty or whitespace-only strings."""
    values = series.dropna()
    return values[values.astype(str).str.strip() != ""]


def to_numbers(series: pd.Series) -> pd.Series:
    """A numeric copy of the column. Values that are not numbers become NaN."""
    if pd.api.types.is_bool_dtype(series):
        return pd.Series(dtype="float64")
    numbers = pd.to_numeric(series, errors="coerce")
    return numbers.where(~numbers.isin([float("inf"), float("-inf")]))


def to_dates(series: pd.Series) -> pd.Series:
    """A datetime copy of the column. Values that are not dates become NaT."""
    if pd.api.types.is_datetime64_any_dtype(series):
        return series
    text = series.astype("string")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            dates = pd.to_datetime(text, errors="coerce", format="mixed")
        except (TypeError, ValueError):
            dates = None
        if dates is None or not pd.api.types.is_datetime64_any_dtype(dates):
            # Values with different UTC offsets are compared in UTC.
            dates = pd.to_datetime(text, errors="coerce", format="mixed", utc=True)
    return dates


def _mostly(parsed: pd.Series, values: pd.Series) -> bool:
    return len(values) > 0 and parsed.notna().sum() / len(values) >= PARSE_THRESHOLD


def detect_kind(series: pd.Series) -> str:
    if series.isna().all():
        return EMPTY
    if pd.api.types.is_bool_dtype(series):
        return CATEGORICAL
    if pd.api.types.is_numeric_dtype(series):
        return NUMERIC
    if pd.api.types.is_datetime64_any_dtype(series):
        return DATETIME

    values = non_blank(series)
    if values.empty:
        return CATEGORICAL
    if _mostly(to_numbers(values), values):
        return NUMERIC

    sample = values.drop_duplicates().head(DATE_SAMPLE_SIZE)
    if _mostly(to_dates(sample), sample):
        return DATETIME

    text = values.astype(str)
    avg_words = text.str.split().str.len().mean()
    unique_ratio = text.nunique() / len(text)
    if avg_words >= TEXT_MIN_AVG_WORDS or (
        unique_ratio >= TEXT_MIN_UNIQUE_RATIO and text.str.len().mean() >= TEXT_MIN_AVG_LENGTH
    ):
        return TEXT
    return CATEGORICAL
