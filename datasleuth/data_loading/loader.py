"""Read uploaded CSV and Excel files into pandas DataFrames.

Original column names and values are preserved: pandas would normally rename blank or
duplicate headers (``Unnamed: 0``, ``name.1``), so the raw header row is read separately
and restored. Structural problems are reported through ``LoadedDataset.issues``.
"""

import codecs
import csv
import io
import zipfile
from dataclasses import dataclass, field

import pandas as pd

from .exceptions import DataLoadingError, EmptyDatasetError, FileParseError, FileTooLargeError
from .validator import ValidationIssue, check_structure, ensure_has_data, validate_file

CSV_ENCODINGS = {"utf-8-sig": "UTF-8", "cp1252": "Windows-1252", "latin-1": "Latin-1"}
CSV_DELIMITERS = ",;\t|"
DELIMITER_NAMES = {",": "Comma", ";": "Semicolon", "\t": "Tab", "|": "Pipe"}
EXCEL_ENGINES = {".xlsx": "openpyxl", ".xls": "xlrd"}
MAX_UNCOMPRESSED_MB = 500


@dataclass
class LoadedDataset:
    data: pd.DataFrame
    file_name: str
    file_type: str
    size_bytes: int
    issues: list[ValidationIssue] = field(default_factory=list)
    encoding: str | None = None
    delimiter: str | None = None
    sheet_name: str | None = None
    sheet_names: list[str] = field(default_factory=list)


def load_dataset(content: bytes, file_name: str, sheet_name: str | None = None) -> LoadedDataset:
    """Validate and read a CSV or Excel file. Raises ``DataLoadingError`` on failure."""
    extension = validate_file(file_name, len(content))
    if extension == ".csv":
        dataset = _load_csv(content, file_name)
    else:
        dataset = _load_excel(content, file_name, extension, sheet_name)
    dataset.issues = check_structure(dataset.data) + dataset.issues
    return dataset


def get_sheet_names(content: bytes, file_name: str) -> list[str]:
    """Return the worksheet names of an Excel file."""
    extension = validate_file(file_name, len(content))
    if extension not in EXCEL_ENGINES:
        return []
    with _open_workbook(content, file_name, extension) as workbook:
        return [str(name) for name in workbook.sheet_names]


# ---------- CSV ----------

def _load_csv(content: bytes, file_name: str) -> LoadedDataset:
    text, encoding = _decode(content, file_name)
    if not text.strip():
        raise EmptyDatasetError(f"'{file_name}' contains no data.")
    delimiter = _detect_delimiter(text)
    short_rows = _check_row_lengths(text, delimiter, file_name)

    try:
        header = pd.read_csv(io.StringIO(text), sep=delimiter, header=None, nrows=1,
                             dtype=str, keep_default_na=False).iloc[0].tolist()
        data = pd.read_csv(io.StringIO(text), sep=delimiter, index_col=False)
    except pd.errors.ParserError as exc:
        raise FileParseError(
            f"'{file_name}' could not be read as CSV because its rows have different numbers "
            f"of columns. Details: {_first_line(exc)}"
        ) from exc
    except (ValueError, UnicodeError) as exc:
        raise FileParseError(f"'{file_name}' could not be read as CSV. Details: {_first_line(exc)}") from exc

    data.columns = _restore_header(header, data.shape[1], file_name)
    ensure_has_data(data, f"'{file_name}'")
    issues = []
    if short_rows:
        issues.append(ValidationIssue(
            "short_rows",
            f"{short_rows} row(s) have fewer values than there are columns. The missing values are shown as empty.",
        ))
    return LoadedDataset(data, file_name, "CSV", len(content), issues=issues,
                         encoding=CSV_ENCODINGS.get(encoding, encoding), delimiter=DELIMITER_NAMES[delimiter])


def _decode(content: bytes, file_name: str) -> tuple[str, str]:
    if content.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        return content.decode("utf-16"), "UTF-16"
    if b"\x00" in content[:4096]:
        raise FileParseError(f"'{file_name}' does not look like a text CSV file. It may be a binary or corrupted file.")
    for encoding in CSV_ENCODINGS:
        try:
            return content.decode(encoding), encoding
        except UnicodeDecodeError:
            continue
    raise FileParseError(f"The text encoding of '{file_name}' could not be detected.")


def _check_row_lengths(text: str, delimiter: str, file_name: str) -> int:
    """Raise if a row has more values than the header; return how many rows have fewer."""
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    header_length = None
    short_rows = 0
    try:
        for row in reader:
            if not row:
                continue
            if header_length is None:
                header_length = len(row)
            elif len(row) > header_length:
                raise FileParseError(
                    f"'{file_name}' could not be read as CSV: line {reader.line_num} has {len(row)} values "
                    f"but the header has {header_length} columns."
                )
            else:
                short_rows += len(row) < header_length
    except csv.Error as exc:
        raise FileParseError(f"'{file_name}' could not be read as CSV. Details: {exc}") from exc
    return short_rows


def _detect_delimiter(text: str) -> str:
    sample = "\n".join(text.splitlines()[:50])
    try:
        return csv.Sniffer().sniff(sample, delimiters=CSV_DELIMITERS).delimiter
    except csv.Error:
        header = sample.splitlines()[0] if sample else ""
        best = max(CSV_DELIMITERS, key=header.count)
        return best if header.count(best) else ","


# ---------- Excel ----------

def _check_unzipped_size(content: bytes, file_name: str) -> None:
    """Reject .xlsx archives that would expand to an unreasonable size (zip bombs)."""
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            total = sum(info.file_size for info in archive.infolist())
    except Exception as exc:  # damaged archives raise BadZipFile, UnicodeDecodeError, OSError, ...
        raise FileParseError(f"'{file_name}' is not a valid Excel file or is corrupted.") from exc
    if total > MAX_UNCOMPRESSED_MB * 1024 * 1024:
        raise FileTooLargeError(
            f"'{file_name}' expands to more than {MAX_UNCOMPRESSED_MB} MB when opened. "
            "Split the workbook or remove unused sheets and try again."
        )


def _open_workbook(content: bytes, file_name: str, extension: str) -> pd.ExcelFile:
    if extension == ".xlsx":
        _check_unzipped_size(content, file_name)
    try:
        return pd.ExcelFile(io.BytesIO(content), engine=EXCEL_ENGINES[extension])
    except ImportError as exc:
        raise FileParseError(
            f"Reading {extension} files requires an extra package ({EXCEL_ENGINES[extension]}). "
            "Install the project requirements or save the file as .xlsx."
        ) from exc
    except Exception as exc:  # engines raise many different error types for corrupt files
        raise FileParseError(f"'{file_name}' is not a valid Excel file or is corrupted.") from exc


def _load_excel(content: bytes, file_name: str, extension: str, sheet_name: str | None) -> LoadedDataset:
    with _open_workbook(content, file_name, extension) as workbook:
        sheet_names = [str(name) for name in workbook.sheet_names]
        if not sheet_names:
            raise EmptyDatasetError(f"'{file_name}' contains no worksheets.")
        sheet = sheet_name if sheet_name is not None else sheet_names[0]
        if sheet not in sheet_names:
            raise DataLoadingError(f"Worksheet '{sheet}' was not found in '{file_name}'.")

        try:
            header_row = workbook.parse(sheet, header=None, nrows=1, dtype=str)
            if header_row.empty:
                raise EmptyDatasetError(f"Worksheet '{sheet}' in '{file_name}' is empty.")
            data = workbook.parse(sheet)
        except DataLoadingError:
            raise
        except Exception as exc:
            raise FileParseError(f"Worksheet '{sheet}' in '{file_name}' could not be read. "
                                 f"Details: {_first_line(exc)}") from exc

    header = ["" if pd.isna(value) else str(value) for value in header_row.iloc[0].tolist()]
    data.columns = _restore_header(header, data.shape[1], file_name)
    ensure_has_data(data, f"Worksheet '{sheet}' in '{file_name}'")
    return LoadedDataset(data, file_name, "Excel", len(content), sheet_name=sheet, sheet_names=sheet_names)


# ---------- Helpers ----------

def _restore_header(header: list[str], column_count: int, file_name: str) -> list[str]:
    if len(header) > column_count:
        raise FileParseError(f"The header row of '{file_name}' does not match the data columns.")
    return header + [""] * (column_count - len(header))


def _first_line(exc: Exception) -> str:
    return str(exc).strip().splitlines()[0] if str(exc).strip() else type(exc).__name__
