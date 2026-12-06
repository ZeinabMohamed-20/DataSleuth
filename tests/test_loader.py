import io

import pandas as pd
import pytest

from datasleuth.data_loading import get_sheet_names, load_dataset
from datasleuth.data_loading.exceptions import (
    DataLoadingError,
    EmptyDatasetError,
    EmptyFileError,
    FileParseError,
    UnsupportedFileTypeError,
)


def excel_bytes(sheets: dict[str, pd.DataFrame]) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name, index=False)
    return buffer.getvalue()


# ---------- CSV ----------

@pytest.mark.parametrize("delimiter, name", [(",", "Comma"), (";", "Semicolon"), ("\t", "Tab"), ("|", "Pipe")])
def test_csv_delimiters(delimiter, name):
    content = f"id{delimiter}city\n1{delimiter}Cairo\n2{delimiter}Giza\n".encode()
    dataset = load_dataset(content, "data.csv")
    assert dataset.delimiter == name
    assert list(dataset.data.columns) == ["id", "city"]
    assert dataset.data.shape == (2, 2)


def test_csv_utf8_bom():
    dataset = load_dataset("name\nZeinab\n".encode("utf-8-sig"), "data.csv")
    assert dataset.encoding == "UTF-8"
    assert list(dataset.data.columns) == ["name"]


def test_csv_windows_1252_fallback():
    dataset = load_dataset("name,city\nJosé,Köln\n".encode("cp1252"), "data.csv")
    assert dataset.encoding == "Windows-1252"
    assert dataset.data.iloc[0].tolist() == ["José", "Köln"]


def test_csv_utf16():
    dataset = load_dataset("a,b\n1,2\n".encode("utf-16"), "data.csv")
    assert dataset.encoding == "UTF-16"


def test_csv_preserves_blank_and_duplicate_headers():
    dataset = load_dataset(b"id,name,,name\n1,a,b,c\n", "data.csv")
    assert list(dataset.data.columns) == ["id", "name", "", "name"]
    assert dataset.data.iloc[0].tolist() == [1, "a", "b", "c"]
    assert {issue.code for issue in dataset.issues} == {"missing_header", "duplicate_columns"}


def test_csv_row_with_extra_values_is_rejected():
    with pytest.raises(FileParseError, match="line 2 has 3 values"):
        load_dataset(b"a,b\n1,2,3\n", "data.csv")


def test_csv_short_rows_are_reported():
    dataset = load_dataset(b"a,b,c\n1,2\n3,4,5\n", "data.csv")
    assert [issue.code for issue in dataset.issues] == ["short_rows"]


def test_csv_headers_only():
    with pytest.raises(EmptyDatasetError, match="no data rows"):
        load_dataset(b"a,b\n", "data.csv")


def test_csv_whitespace_only():
    with pytest.raises(EmptyDatasetError):
        load_dataset(b"  \n\n", "data.csv")


def test_csv_binary_content():
    with pytest.raises(FileParseError, match="does not look like a text CSV"):
        load_dataset(b"PK\x03\x04\x00\x00binary", "data.csv")


def test_empty_file():
    with pytest.raises(EmptyFileError):
        load_dataset(b"", "data.csv")


def test_unsupported_file():
    with pytest.raises(UnsupportedFileTypeError):
        load_dataset(b"hello", "notes.txt")


# ---------- Excel ----------

def test_excel_sheet_selection():
    content = excel_bytes({
        "Customers": pd.DataFrame({"id": [1, 2], "name": ["a", "b"]}),
        "Orders": pd.DataFrame({"order": [10], "total": [9.5]}),
    })
    assert get_sheet_names(content, "book.xlsx") == ["Customers", "Orders"]

    first = load_dataset(content, "book.xlsx")
    assert first.sheet_name == "Customers"
    assert first.data.shape == (2, 2)

    orders = load_dataset(content, "book.xlsx", sheet_name="Orders")
    assert list(orders.data.columns) == ["order", "total"]
    assert orders.sheet_names == ["Customers", "Orders"]


def test_excel_empty_sheet():
    content = excel_bytes({"Data": pd.DataFrame({"a": [1]}), "Empty": pd.DataFrame()})
    with pytest.raises(EmptyDatasetError, match="'Empty'"):
        load_dataset(content, "book.xlsx", sheet_name="Empty")


def test_excel_preserves_duplicate_headers():
    buffer = io.BytesIO()
    pd.DataFrame([["x", "x"], [1, 2]]).to_excel(buffer, index=False, header=False)
    dataset = load_dataset(buffer.getvalue(), "book.xlsx")
    assert list(dataset.data.columns) == ["x", "x"]
    assert [issue.code for issue in dataset.issues] == ["duplicate_columns"]


def test_excel_unknown_sheet():
    content = excel_bytes({"Data": pd.DataFrame({"a": [1]})})
    with pytest.raises(DataLoadingError, match="not found"):
        load_dataset(content, "book.xlsx", sheet_name="Missing")


@pytest.mark.parametrize("name", ["book.xlsx", "book.xls"])
def test_invalid_excel(name):
    with pytest.raises(FileParseError, match="not a valid Excel file"):
        load_dataset(b"this is not a spreadsheet", name)


def test_csv_ragged_semicolon_rows_keep_semicolon_delimiter():
    content = b"a;b;c\n1;2\n3;4;5\n6\n7;8;9\n"
    dataset = load_dataset(content, "ragged.csv")
    assert dataset.delimiter == "Semicolon"
    assert list(dataset.data.columns) == ["a", "b", "c"]
    assert any(issue.code == "short_rows" for issue in dataset.issues)


def test_excel_that_expands_too_much_is_rejected(monkeypatch):
    from datasleuth.data_loading import loader
    from datasleuth.data_loading.exceptions import FileTooLargeError

    monkeypatch.setattr(loader, "MAX_UNCOMPRESSED_MB", 0.001)
    content = excel_bytes({"Sheet1": pd.DataFrame({"a": range(500)})})
    with pytest.raises(FileTooLargeError):
        get_sheet_names(content, "big.xlsx")
    with pytest.raises(FileTooLargeError):
        load_dataset(content, "big.xlsx")


def test_excel_with_invalid_zip_entry_name_is_rejected_cleanly():
    import zipfile

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("x.xml", "data")
    content = bytearray(buffer.getvalue())
    for marker in (b"PK\x03\x04", b"PK\x01\x02"):
        start = content.find(marker)
        name_at = start + (30 if marker == b"PK\x03\x04" else 46)
        content[name_at] = 0xFF
        flags_at = start + (6 if marker == b"PK\x03\x04" else 8)
        content[flags_at + 1] |= 0x08
    with pytest.raises(FileParseError):
        get_sheet_names(bytes(content), "broken.xlsx")
