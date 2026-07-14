from __future__ import annotations
import logging
from typing import Annotated, List
from fastapi import APIRouter, File, HTTPException, UploadFile, status
from app.schemas.upload import UploadResponse
from app.services.upload_service import (
    FileTooLargeError,
    UploadService,
    UploadStorageError,
    UploadValidationError,
)

router = APIRouter()
logger = logging.getLogger("app.main")
service = UploadService()


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_200_OK)
async def upload_documents(files: Annotated[List[UploadFile], File(...)]) -> UploadResponse:
    """Accepts one or more contract documents and stores them safely on disk."""

    logger.info("Upload Started", extra={"component": "upload"})

    try:
        uploaded_files = await service.upload_files(files)
    except FileTooLargeError as exc:
        logger.exception("Upload Failed", extra={"component": "upload", "reason": "file_too_large"})
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail=str(exc)) from exc
    except UploadValidationError as exc:
        logger.exception("Upload Failed", extra={"component": "upload", "reason": "validation_error"})
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except UploadStorageError as exc:
        logger.exception("Upload Failed", extra={"component": "upload", "reason": "storage_error"})
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc)) from exc

    logger.info(
        "Upload Success",
        extra={"component": "upload", "uploaded_count": len(uploaded_files)},
    )
    return UploadResponse(status="success", uploaded_files=uploaded_files)
