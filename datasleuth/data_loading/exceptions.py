"""Errors raised when a dataset cannot be loaded.

Each error carries a user-facing message that the interface can show directly.
"""


class DataLoadingError(Exception):
    """Base class for all data loading errors."""


class UnsupportedFileTypeError(DataLoadingError):
    """The file extension is not supported."""


class FileTooLargeError(DataLoadingError):
    """The file exceeds the maximum allowed size."""


class EmptyFileError(DataLoadingError):
    """The file has no content."""


class FileParseError(DataLoadingError):
    """The file content is invalid or cannot be read."""


class EmptyDatasetError(DataLoadingError):
    """The file was read but contains no usable data."""
