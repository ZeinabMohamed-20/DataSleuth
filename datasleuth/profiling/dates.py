"""Ranges and frequencies for date/time columns. The original values are not converted."""

from dataclasses import dataclass

import pandas as pd

from .column_types import non_blank, to_dates


@dataclass
class DatetimeProfile:
    position: int
    name: str
    count: int
    missing: int
    invalid: int
    earliest: pd.Timestamp | None = None
    latest: pd.Timestamp | None = None
    range_days: int | None = None
    most_frequent_year: int | None = None
    most_frequent_month: str | None = None


def profile_datetime(position: int, series: pd.Series) -> DatetimeProfile:
    dates = to_dates(series).dropna()
    missing = int(series.isna().sum()) + (len(series.dropna()) - len(non_blank(series)))
    profile = DatetimeProfile(
        position=position,
        name=series.name,
        count=len(dates),
        missing=missing,
        invalid=len(series) - missing - len(dates),
    )
    if dates.empty:
        return profile

    profile.earliest, profile.latest = dates.min(), dates.max()
    # Python datetimes avoid pandas' Timedelta limit (about 292 years).
    profile.range_days = (profile.latest.to_pydatetime() - profile.earliest.to_pydatetime()).days
    profile.most_frequent_year = int(dates.dt.year.mode().min())
    profile.most_frequent_month = dates.dt.strftime("%Y-%m").mode().min()
    return profile
