from __future__ import annotations

import re
from pathlib import Path
from typing import Tuple

from fastapi import UploadFile

MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024
ALLOWED_EXTENSIONS = {".pdf", ".docx"}


class UploadValidationError(ValueError):
    """Raised when uploaded file metadata or content is invalid."""


class FileTooLargeError(UploadValidationError):
    """Raised when the uploaded file exceeds the configured size limit."""


def sanitize_filename(filename: str) -> str:
    """Normalizes a user-provided filename to a safe storage name."""

    if not filename or not filename.strip():
        raise UploadValidationError("Uploaded file is missing a filename.")

    candidate = Path(filename).name.strip()
    candidate = re.sub(r"\s+", "_", candidate)
    candidate = re.sub(r"[^A-Za-z0-9._-]", "_", candidate)
    candidate = candidate.strip("._-")

    if not candidate:
        raise UploadValidationError("Uploaded filename is invalid after sanitization.")

    return candidate


def validate_upload_file(file: UploadFile, max_size_bytes: int = MAX_FILE_SIZE_BYTES) -> Tuple[str, str, int]:
    """Validates extension, filename, and size for a single uploaded file."""

    if not file.filename:
        raise UploadValidationError("Uploaded file is missing a filename.")

    sanitized_name = sanitize_filename(file.filename)
    extension = Path(sanitized_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise UploadValidationError(
            f"Unsupported file type '{extension or 'unknown'}'. Only PDF and DOCX files are allowed."
        )

    size_bytes = _get_file_size(file)
    if size_bytes > max_size_bytes:
        raise FileTooLargeError(f"File '{sanitized_name}' exceeds the 50 MB upload limit.")

    return sanitized_name, extension, size_bytes


def _get_file_size(file: UploadFile) -> int:
    """Reads the current file size from the underlying stream without consuming the content."""

    current_position = file.file.tell()
    file.file.seek(0, 2)
    size_bytes = file.file.tell()
    file.file.seek(current_position)
    return size_bytes
