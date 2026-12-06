"""Run every profiler on a dataset and collect the results in one object."""

from dataclasses import dataclass, field

import pandas as pd

from .categorical import CategoricalProfile, profile_categorical
from .column_types import CATEGORICAL, DATETIME, NUMERIC, TEXT, detect_kind
from .dates import DatetimeProfile, profile_datetime
from .numeric import NumericProfile, profile_numeric
from .overview import ColumnSummary, DatasetOverview, build_overview, summarize_column
from .text import TextProfile, profile_text


@dataclass
class DatasetProfile:
    overview: DatasetOverview
    columns: list[ColumnSummary]
    numeric: list[NumericProfile] = field(default_factory=list)
    categorical: list[CategoricalProfile] = field(default_factory=list)
    datetime: list[DatetimeProfile] = field(default_factory=list)
    text: list[TextProfile] = field(default_factory=list)


def profile_dataset(df: pd.DataFrame, file_size_bytes: int | None = None) -> DatasetProfile:
    """Profile a DataFrame. The DataFrame itself is only read, never modified."""
    profile = DatasetProfile(overview=build_overview(df, file_size_bytes), columns=[])
    for position in range(df.shape[1]):
        series = df.iloc[:, position]
        kind = detect_kind(series)
        profile.columns.append(summarize_column(position, series, kind))
        if kind == NUMERIC:
            profile.numeric.append(profile_numeric(position, series))
        elif kind == CATEGORICAL:
            profile.categorical.append(profile_categorical(position, series))
        elif kind == DATETIME:
            profile.datetime.append(profile_datetime(position, series))
        elif kind == TEXT:
            profile.text.append(profile_text(position, series))
    return profile
