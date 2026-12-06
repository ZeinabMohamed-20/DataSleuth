"""Small helpers shared by the profilers."""

import math


def number(value) -> float | None:
    """A plain float, or None for missing, NaN and infinite values."""
    if value is None:
        return None
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(value) or math.isinf(value) else value


def percent(part: float, whole: float) -> float:
    return round(100 * part / whole, 2) if whole else 0.0
