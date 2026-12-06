"""Statistics for numerical columns, including IQR outlier detection."""

from dataclasses import dataclass

import pandas as pd

from .column_types import non_blank, to_numbers
from .stats import number, percent

# Below this many values, quartile-based outlier detection is not meaningful.
MIN_VALUES_FOR_OUTLIERS = 4


@dataclass
class NumericProfile:
    position: int
    name: str
    count: int
    missing: int
    invalid: int
    mean: float | None = None
    median: float | None = None
    mode: float | None = None
    std: float | None = None
    variance: float | None = None
    minimum: float | None = None
    maximum: float | None = None
    range: float | None = None
    q1: float | None = None
    q2: float | None = None
    q3: float | None = None
    iqr: float | None = None
    skewness: float | None = None
    lower_bound: float | None = None
    upper_bound: float | None = None
    outliers: int | None = None
    outliers_pct: float | None = None


def profile_numeric(position: int, series: pd.Series) -> NumericProfile:
    """Profile one column. Text that is not a number is counted as invalid, never changed."""
    numbers = to_numbers(series)
    values = numbers.dropna()
    missing = int(series.isna().sum()) + (len(series.dropna()) - len(non_blank(series)))
    profile = NumericProfile(
        position=position,
        name=series.name,
        count=len(values),
        missing=missing,
        invalid=len(series) - missing - len(values),
    )
    if values.empty:
        return profile

    # Quartiles are computed on values shifted by the minimum: subtracting as Python ints
    # avoids int64 wrap-around, and the float64 copy keeps precision for closely spaced
    # large integers (e.g. nanosecond timestamps).
    offset = int(values.min()) if pd.api.types.is_integer_dtype(values) else 0
    shifted = (values.astype(object) - offset).astype("float64") if offset else values.astype("float64")
    q1, q2, q3 = (number(shifted.quantile(q)) for q in (0.25, 0.5, 0.75))

    counts = values.value_counts()
    profile.mean = number(values.mean())
    profile.mode = number(counts.index[counts == counts.max()].min()) if counts.max() > 1 else None
    profile.std = number(values.std())
    profile.variance = number(values.var())
    profile.minimum = number(values.min())
    profile.maximum = number(values.max())
    profile.range = number(profile.maximum - profile.minimum)
    profile.skewness = number(values.skew()) if profile.std else None
    profile.q1, profile.q2, profile.q3 = (None if q is None else q + offset for q in (q1, q2, q3))
    profile.median = profile.q2
    if q1 is None or q3 is None:
        return profile
    profile.iqr = number(q3 - q1)

    if len(values) >= MIN_VALUES_FOR_OUTLIERS and profile.iqr is not None:
        lower, upper = q1 - 1.5 * profile.iqr, q3 + 1.5 * profile.iqr
        profile.lower_bound, profile.upper_bound = lower + offset, upper + offset
        profile.outliers = int(((shifted < lower) | (shifted > upper)).sum())
        profile.outliers_pct = percent(profile.outliers, len(values))
    return profile
