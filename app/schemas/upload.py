from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class UploadedFileResponse(BaseModel):
    """Response payload for a successfully uploaded document."""

    document_id: str = Field(..., description="Unique identifier for the uploaded document")
    original_name: str = Field(..., description="Original uploaded filename")
    stored_name: str = Field(..., description="Filename used when storing the document")
    extension: str = Field(..., description="Normalized file extension")
    size_bytes: int = Field(..., ge=0, description="Stored file size in bytes")
    content_type: str = Field(..., description="Detected MIME content type")
    uploaded_at: datetime = Field(..., description="ISO8601 timestamp for when the file was uploaded")


class UploadResponse(BaseModel):
    """Top-level response payload for the upload endpoint."""

    status: str = Field(default="success")
    uploaded_files: list[UploadedFileResponse] = Field(default_factory=list)
