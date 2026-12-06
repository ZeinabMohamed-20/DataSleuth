"""Length and word statistics for free-text columns."""

from dataclasses import dataclass

import pandas as pd

from .stats import number, percent


@dataclass
class TextProfile:
    position: int
    name: str
    count: int
    missing: int
    unique: int
    unique_pct: float
    empty_strings: int
    whitespace_only: int
    avg_length: float | None = None
    min_length: int | None = None
    max_length: int | None = None
    avg_words: float | None = None


def profile_text(position: int, series: pd.Series) -> TextProfile:
    values = series.dropna().astype(str)
    stripped = values.str.strip()
    filled = values[stripped != ""]
    profile = TextProfile(
        position=position,
        name=series.name,
        count=len(values),
        missing=int(series.isna().sum()),
        unique=int(values.nunique()),
        unique_pct=percent(values.nunique(), len(values)),
        empty_strings=int((values == "").sum()),
        whitespace_only=int(((values != "") & (stripped == "")).sum()),
    )
    if filled.empty:
        return profile

    lengths = filled.str.len()
    profile.avg_length = round(number(lengths.mean()), 2)
    profile.min_length = int(lengths.min())
    profile.max_length = int(lengths.max())
    profile.avg_words = round(number(filled.str.split().str.len().mean()), 2)
    return profile
