"""Dataset-level overview: size, memory, missing values, duplicates and completeness."""

from dataclasses import dataclass

import pandas as pd

from .column_types import KIND_LABELS
from .stats import percent


@dataclass
class ColumnSummary:
    position: int
    name: str
    dtype: str
    kind: str
    missing: int
    missing_pct: float
    unique: int
    unique_pct: float

    @property
    def kind_label(self) -> str:
        return KIND_LABELS[self.kind]


@dataclass
class DatasetOverview:
    rows: int
    columns: int
    memory_bytes: int
    file_size_bytes: int | None
    missing_cells: int
    completeness_pct: float
    duplicate_rows: int
    duplicate_rows_pct: float


def summarize_column(position: int, series: pd.Series, kind: str) -> ColumnSummary:
    rows = len(series)
    missing = int(series.isna().sum())
    unique = int(series.nunique(dropna=True))
    return ColumnSummary(
        position=position,
        name=series.name,
        dtype=str(series.dtype),
        kind=kind,
        missing=missing,
        missing_pct=percent(missing, rows),
        unique=unique,
        unique_pct=percent(unique, rows - missing),
    )


def build_overview(df: pd.DataFrame, file_size_bytes: int | None = None) -> DatasetOverview:
    rows, columns = df.shape
    missing_cells = int(df.isna().sum().sum())
    # Positional column labels so duplicate column names cannot break the duplicate check.
    duplicate_rows = int(df.set_axis(range(columns), axis=1).duplicated().sum()) if columns else 0
    return DatasetOverview(
        rows=rows,
        columns=columns,
        memory_bytes=int(df.memory_usage(deep=True).sum()),
        file_size_bytes=file_size_bytes,
        missing_cells=missing_cells,
        completeness_pct=round(100 - percent(missing_cells, rows * columns), 2) if rows * columns else 0.0,
        duplicate_rows=duplicate_rows,
        duplicate_rows_pct=percent(duplicate_rows, rows),
    )
