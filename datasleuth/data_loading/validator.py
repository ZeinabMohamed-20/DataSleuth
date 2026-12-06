"""Validation of uploaded files and of the structure of loaded datasets.

Blocking problems raise a ``DataLoadingError``. Non-blocking structural problems are
returned as ``ValidationIssue`` objects so they can be reported without changing the data.
"""

from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from .exceptions import EmptyDatasetError, EmptyFileError, FileTooLargeError, UnsupportedFileTypeError

SUPPORTED_EXTENSIONS = (".csv", ".xlsx", ".xls")
MAX_FILE_SIZE_MB = 50


@dataclass(frozen=True)
class ValidationIssue:
    code: str
    message: str
    columns: list[int] = field(default_factory=list)


def get_extension(file_name: str) -> str:
    return Path(file_name).suffix.lower()


def validate_file(file_name: str, size_bytes: int, max_size_mb: float = MAX_FILE_SIZE_MB) -> str:
    """Check extension and size before reading. Returns the normalized extension."""
    extension = get_extension(file_name)
    if extension not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(SUPPORTED_EXTENSIONS)
        found = extension or "no extension"
        raise UnsupportedFileTypeError(f"Unsupported file type ({found}). Please upload one of: {supported}.")
    if size_bytes == 0:
        raise EmptyFileError(f"'{file_name}' is empty (0 bytes). Please upload a file that contains data.")
    if size_bytes > max_size_mb * 1024 * 1024:
        size_mb = size_bytes / (1024 * 1024)
        raise FileTooLargeError(
            f"'{file_name}' is {size_mb:.1f} MB, which exceeds the {max_size_mb:g} MB limit. "
            "Please upload a smaller file or a sample of the data."
        )
    return extension


def ensure_has_data(df: pd.DataFrame, source: str) -> None:
    """Raise if the dataset has no columns or no data rows."""
    if df.shape[1] == 0:
        raise EmptyDatasetError(f"{source} contains no data.")
    if df.shape[0] == 0:
        raise EmptyDatasetError(f"{source} has column headers but no data rows.")


def check_structure(df: pd.DataFrame) -> list[ValidationIssue]:
    """Report structural problems with column headers. The dataset is not modified."""
    names = [str(name) for name in df.columns]
    issues = []

    missing = [i for i, name in enumerate(names) if not name.strip()]
    if missing:
        positions = ", ".join(str(i + 1) for i in missing)
        issues.append(ValidationIssue(
            "missing_header",
            f"{len(missing)} column(s) have no header (column position {positions}).",
            missing,
        ))

    counts = Counter(name for name in names if name.strip())
    duplicates = [name for name, count in counts.items() if count > 1]
    if duplicates:
        listed = ", ".join(f"'{name}' ({counts[name]}x)" for name in duplicates)
        issues.append(ValidationIssue(
            "duplicate_columns",
            f"Duplicate column names found: {listed}.",
            [i for i, name in enumerate(names) if name in duplicates],
        ))

    padded = [i for i, name in enumerate(names) if name.strip() and name != name.strip()]
    if padded:
        listed = ", ".join(f"'{names[i]}'" for i in padded)
        issues.append(ValidationIssue(
            "header_whitespace",
            f"Column names with leading or trailing spaces: {listed}.",
            padded,
        ))

    return issues
