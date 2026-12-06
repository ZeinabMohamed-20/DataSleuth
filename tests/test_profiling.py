import numpy as np
import pandas as pd
import pytest

from datasleuth.profiling import detect_kind, profile_dataset
from datasleuth.profiling.categorical import profile_categorical
from datasleuth.profiling.dates import profile_datetime
from datasleuth.profiling.numeric import profile_numeric
from datasleuth.profiling.overview import build_overview
from datasleuth.profiling.text import profile_text


# ---------- Column type detection ----------

@pytest.mark.parametrize("values, kind", [
    ([1, 2, 3], "numeric"),
    ([1.5, None, 2.0], "numeric"),
    (["1", "2", "3", "4", "x"], "numeric"),
    (["2024-01-01", "2024/02/03", "2024-03-04"], "datetime"),
    (["red", "blue", "red", "green"], "categorical"),
    ([True, False, True], "categorical"),
    (["this is a longer comment", "another free text answer here", "short but three words"], "text"),
    ([None, None], "empty"),
])
def test_detect_kind(values, kind):
    assert detect_kind(pd.Series(values)) == kind


def test_detect_kind_native_datetime():
    assert detect_kind(pd.Series(pd.to_datetime(["2024-01-01", "2024-02-01"]))) == "datetime"


# ---------- Overview ----------

def test_overview_counts():
    df = pd.DataFrame({"a": [1, 1, None], "b": ["x", "x", "y"]})
    overview = build_overview(df, file_size_bytes=123)
    assert (overview.rows, overview.columns) == (3, 2)
    assert overview.missing_cells == 1
    assert overview.completeness_pct == pytest.approx(83.33)
    assert overview.duplicate_rows == 1
    assert overview.file_size_bytes == 123
    assert overview.memory_bytes > 0


def test_overview_with_duplicate_column_names():
    df = pd.DataFrame([[1, 1], [1, 1]], columns=["x", "x"])
    assert build_overview(df).duplicate_rows == 1


def test_column_summary():
    profile = profile_dataset(pd.DataFrame({"a": [1, 2, 2, None]}))
    column = profile.columns[0]
    assert (column.missing, column.missing_pct, column.unique) == (1, 25.0, 2)
    assert column.kind_label == "Numerical"


# ---------- Numerical ----------

def test_numeric_statistics():
    p = profile_numeric(0, pd.Series([1, 2, 2, 3, 4, 100]))
    assert p.mean == pytest.approx(18.6667, rel=1e-4)
    assert p.median == 2.5
    assert p.mode == 2
    assert (p.minimum, p.maximum, p.range) == (1, 100, 99)
    assert (p.q1, p.q2, p.q3, p.iqr) == (2, 2.5, 3.75, 1.75)
    assert p.std == pytest.approx(pd.Series([1, 2, 2, 3, 4, 100]).std())
    assert p.variance == pytest.approx(p.std ** 2)
    assert p.skewness > 0
    assert (p.outliers, p.outliers_pct) == (1, 16.67)


def test_numeric_constant_column():
    p = profile_numeric(0, pd.Series([5, 5, 5, 5]))
    assert (p.std, p.range, p.iqr, p.skewness, p.outliers) == (0, 0, 0, None, 0)


def test_numeric_no_mode_when_all_unique():
    assert profile_numeric(0, pd.Series([1, 2, 3])).mode is None


def test_numeric_insufficient_data():
    p = profile_numeric(0, pd.Series([7.0]))
    assert p.mean == 7 and p.std is None and p.skewness is None
    assert p.outliers is None


def test_numeric_all_missing():
    p = profile_numeric(0, pd.Series([np.nan, np.nan]))
    assert (p.count, p.missing, p.mean, p.outliers) == (0, 2, None, None)


def test_numeric_invalid_values_are_counted_not_changed():
    series = pd.Series(["10", "20", "abc", None, " ", "inf"])
    p = profile_numeric(0, series)
    assert (p.count, p.missing, p.invalid) == (2, 2, 2)
    assert p.mean == 15
    assert series.tolist() == ["10", "20", "abc", None, " ", "inf"]


# ---------- Categorical ----------

def test_categorical_profile():
    series = pd.Series(["a"] * 5 + ["b"] * 3 + ["", "  ", None])
    p = profile_categorical(0, series)
    assert (p.most_frequent, p.most_frequent_count) == ("a", 5)
    assert (p.count, p.missing, p.unique) == (10, 1, 4)
    assert p.cardinality_pct == 40.0
    assert (p.empty_strings, p.whitespace_only) == (1, 1)
    assert p.top_values[0] == ("a", 5, 50.0)


def test_categorical_top_values_are_limited():
    p = profile_categorical(0, pd.Series([f"v{i}" for i in range(25)]))
    assert len(p.top_values) == 10
    assert p.other_values == 15


def test_categorical_all_missing():
    p = profile_categorical(0, pd.Series([None, None], dtype=object))
    assert (p.unique, p.most_frequent, p.top_values) == (0, None, [])


# ---------- Date/time ----------

def test_datetime_profile():
    series = pd.Series(["2024-01-15", "2024-03-01", "2024/03/20", "not a date", None, "2023-12-31"])
    p = profile_datetime(0, series)
    assert (p.count, p.missing, p.invalid) == (4, 1, 1)
    assert p.earliest == pd.Timestamp("2023-12-31")
    assert p.latest == pd.Timestamp("2024-03-20")
    assert p.range_days == 80
    assert p.most_frequent_year == 2024
    assert p.most_frequent_month == "2024-03"
    assert series.iloc[0] == "2024-01-15"


def test_datetime_all_invalid():
    p = profile_datetime(0, pd.Series(["x", "y"]))
    assert (p.count, p.invalid, p.earliest) == (0, 2, None)


# ---------- Text ----------

def test_text_profile():
    p = profile_text(0, pd.Series(["hello world", "a b c d", "", "   ", None]))
    assert (p.count, p.missing, p.empty_strings, p.whitespace_only) == (4, 1, 1, 1)
    assert (p.min_length, p.max_length, p.avg_length) == (7, 11, 9.0)
    assert p.avg_words == 3.0


def test_text_all_blank():
    p = profile_text(0, pd.Series(["", " "]))
    assert p.avg_length is None and p.avg_words is None


# ---------- Full dataset ----------

def test_profile_dataset_groups_columns_and_does_not_modify_data():
    df = pd.DataFrame({
        "id": [1, 2, 3, 4],
        "city": ["Cairo", "Giza", "Cairo", "Giza"],
        "joined": ["2024-01-01", "2024-02-01", "2024-03-01", None],
        "comment": ["very happy with it", "would buy this again", "not what I expected", "fine overall I think"],
        "blank": [None, None, None, None],
        "": [1, 2, 3, 4],
    })
    original = df.copy()
    profile = profile_dataset(df, file_size_bytes=10)
    assert [p.name for p in profile.numeric] == ["id", ""]
    assert [p.name for p in profile.categorical] == ["city"]
    assert [p.name for p in profile.datetime] == ["joined"]
    assert [p.name for p in profile.text] == ["comment"]
    assert profile.columns[4].kind == "empty"
    pd.testing.assert_frame_equal(df, original)


def test_boolean_column_is_profiled_as_categorical():
    profile = profile_dataset(pd.DataFrame({"active": [True, False, True]}))
    assert bool(profile.categorical[0].most_frequent) is True
    assert profile.categorical[0].empty_strings == 0


def test_dates_with_mixed_utc_offsets_are_profiled():
    series = pd.Series(["2024-01-01T00:00:00+02:00", "2024-01-02T00:00:00+05:00", "2024-01-03"], name="d")
    assert detect_kind(series) == "datetime"
    profile = profile_datetime(0, series)
    assert profile.count == 3 and profile.invalid == 0
    assert profile.range_days == 2


def test_date_range_longer_than_timedelta_limit():
    series = pd.Series(pd.to_datetime(["1700-01-01", "2200-01-01", "2000-01-01"]), name="d")
    profile = profile_datetime(0, series)
    assert profile.range_days == (pd.Timestamp("2200-01-01").to_pydatetime() - pd.Timestamp("1700-01-01").to_pydatetime()).days


def test_numeric_quartiles_of_huge_integers_do_not_wrap():
    big = 2**63 - 1
    profile = profile_numeric(0, pd.Series(np.array([-big, big, 0, 5], dtype="int64"), name="x"))
    assert profile.q1 < 0 < profile.q3


def test_numeric_quartiles_that_overflow_do_not_crash():
    profile = profile_numeric(0, pd.Series([-1.7e308, 1.7e308], name="x"))
    assert profile.minimum == -1.7e308 and profile.maximum == 1.7e308
    assert profile.range is None and profile.outliers is None


def test_numeric_outliers_of_close_large_integers_are_exact():
    base = 1_700_000_000_000_000_000
    values = [base + step for step in (0, 1, 2, 3, 4, 5, 6, 7, 1000)]
    profile = profile_numeric(0, pd.Series(np.array(values, dtype="int64"), name="ts"))
    assert profile.iqr == 4
    assert profile.outliers == 1
