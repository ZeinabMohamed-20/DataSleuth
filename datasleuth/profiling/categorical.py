"""Frequencies and cardinality for categorical columns."""

from dataclasses import dataclass, field

import pandas as pd

from .stats import percent

TOP_N = 10


@dataclass
class CategoricalProfile:
    position: int
    name: str
    count: int
    missing: int
    unique: int
    cardinality_pct: float
    most_frequent: object = None
    most_frequent_count: int = 0
    empty_strings: int = 0
    whitespace_only: int = 0
    # (value, count, percent of non-missing values) for the most frequent values only.
    top_values: list[tuple[object, int, float]] = field(default_factory=list)
    other_values: int = 0


def profile_categorical(position: int, series: pd.Series, top_n: int = TOP_N) -> CategoricalProfile:
    values = series.dropna()
    counts = values.value_counts()
    as_text = values[values.map(lambda v: isinstance(v, str))].astype(str)
    profile = CategoricalProfile(
        position=position,
        name=series.name,
        count=len(values),
        missing=int(series.isna().sum()),
        unique=len(counts),
        cardinality_pct=percent(len(counts), len(values)),
        empty_strings=int((as_text == "").sum()),
        whitespace_only=int(((as_text != "") & (as_text.str.strip() == "")).sum()),
    )
    if counts.empty:
        return profile

    profile.most_frequent = counts.index[0]
    profile.most_frequent_count = int(counts.iloc[0])
    profile.top_values = [
        (value, int(count), percent(count, len(values))) for value, count in counts.head(top_n).items()
    ]
    profile.other_values = max(len(counts) - top_n, 0)
    return profile
