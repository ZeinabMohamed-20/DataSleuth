import pandas as pd
import pytest

from datasleuth.data_loading.exceptions import (
    EmptyDatasetError,
    EmptyFileError,
    FileTooLargeError,
    UnsupportedFileTypeError,
)
from datasleuth.data_loading.validator import check_structure, ensure_has_data, validate_file


@pytest.mark.parametrize("name", ["data.csv", "DATA.CSV", "book.xlsx", "old.xls"])
def test_supported_extensions(name):
    assert validate_file(name, 10).startswith(".")


@pytest.mark.parametrize("name", ["notes.txt", "data.json", "noextension"])
def test_unsupported_extension(name):
    with pytest.raises(UnsupportedFileTypeError):
        validate_file(name, 10)


def test_empty_file():
    with pytest.raises(EmptyFileError):
        validate_file("data.csv", 0)


def test_file_too_large():
    with pytest.raises(FileTooLargeError, match="exceeds the 1 MB limit"):
        validate_file("data.csv", 2 * 1024 * 1024, max_size_mb=1)


def test_dataset_without_rows():
    with pytest.raises(EmptyDatasetError, match="no data rows"):
        ensure_has_data(pd.DataFrame(columns=["a"]), "file")


def test_dataset_without_columns():
    with pytest.raises(EmptyDatasetError, match="contains no data"):
        ensure_has_data(pd.DataFrame(), "file")


def test_clean_structure_has_no_issues():
    assert check_structure(pd.DataFrame(columns=["id", "name"])) == []


def test_structure_issues_are_reported():
    df = pd.DataFrame([[1, 2, 3, 4]], columns=["id", "", "id", " name"])
    issues = {issue.code: issue for issue in check_structure(df)}
    assert issues["missing_header"].columns == [1]
    assert issues["duplicate_columns"].columns == [0, 2]
    assert issues["header_whitespace"].columns == [3]
    assert list(df.columns) == ["id", "", "id", " name"]
