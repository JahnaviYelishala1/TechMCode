from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence
from uuid import uuid4

from fastapi import UploadFile

from app.schemas.upload import UploadedFileResponse
from app.utils.file_utils import (
    FileTooLargeError,
    UploadValidationError,
    validate_upload_file,
)


class UploadStorageError(RuntimeError):
    """Raised when a file cannot be written to disk."""


class UploadService:
    """Handles validation and persistence for uploaded contract documents."""

    def __init__(self, upload_dir: Path | None = None) -> None:
        self.upload_dir = upload_dir or Path(__file__).resolve().parents[2] / "uploads"
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    async def upload_files(self, files: Sequence[UploadFile]) -> list[UploadedFileResponse]:
        """Validates and stores a collection of uploaded files."""

        if not files:
            raise UploadValidationError("At least one file must be provided.")

        uploaded_files: list[UploadedFileResponse] = []

        for upload_file in files:
            sanitized_name, extension, size_bytes = validate_upload_file(upload_file)
            document_id = str(uuid4())
            stored_name = f"{document_id}_{sanitized_name}"
            destination = self._build_destination_path(stored_name)

            try:
                content = await upload_file.read()
            except Exception as exc:  # pragma: no cover - defensive guard
                raise UploadStorageError(f"Unable to read uploaded file '{sanitized_name}'.") from exc

            try:
                destination.write_bytes(content)
            except Exception as exc:  # pragma: no cover - defensive guard
                raise UploadStorageError(f"Unable to store uploaded file '{sanitized_name}'.") from exc

            uploaded_files.append(
                UploadedFileResponse(
                    document_id=document_id,
                    original_name=sanitized_name,
                    stored_name=destination.name,
                    extension=extension,
                    size_bytes=size_bytes,
                    content_type=upload_file.content_type or "application/octet-stream",
                    uploaded_at=datetime.now(timezone.utc),
                )
            )

        return uploaded_files

    def _build_destination_path(self, stored_name: str) -> Path:
        """Creates a unique destination path that never overwrites an existing file."""

        destination = self.upload_dir / stored_name
        if destination.exists():
            unique_name = f"{uuid4().hex}_{stored_name}"
            destination = self.upload_dir / unique_name

        return destination
