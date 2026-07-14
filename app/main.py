from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.upload import router as upload_router
from app.core.config import settings
from app.core.logging import configure_logging

logger = logging.getLogger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handles application startup and shutdown hooks."""

    configure_logging(settings)
    logger.info("Application startup complete", extra={"component": "startup"})
    yield
    logger.info("Application shutdown complete", extra={"component": "shutdown"})


app = FastAPI(
    title=settings.project_name,
    version="0.1.0",
    description="AI-powered Contract & SOW Risk Analyzer backend skeleton.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload_router, prefix="/api", tags=["upload"])


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint for basic service discovery."""

    return {"message": settings.project_name, "status": "ok"}


@app.get("/health")
async def health() -> dict[str, str]:
    """Health endpoint used by infrastructure and monitoring."""

    return {"status": "ok", "environment": settings.environment}
