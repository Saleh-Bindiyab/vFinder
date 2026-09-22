"""
vFinder — FastAPI Application Entry Point
=========================================
This module bootstraps the FastAPI application, configures middleware,
mounts routers, and manages the application lifespan (startup/shutdown).
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging

# Configure logging before anything else
configure_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """
    Manage application startup and shutdown events.

    Startup:  initialise connections, load models (future milestones).
    Shutdown: close connections, release resources.
    """
    logger.info(
        "Starting %s v%s [env=%s]",
        settings.APP_NAME,
        settings.APP_VERSION,
        settings.APP_ENV,
    )
    # Future milestones: initialise DB pool, load YOLO model, etc.
    yield
    logger.info("Shutting down %s", settings.APP_NAME)
    # Future milestones: release GPU/camera resources here


def create_application() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    application = FastAPI(
        title=settings.APP_NAME,
        description=(
            "vFinder — Vehicle Detection and Tracking System for Large Parking Areas. "
            "REST API for vehicle search, parking session management, "
            "and real-time monitoring."
        ),
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────────────────────
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ───────────────────────────────────────────────────────────────
    application.include_router(api_router, prefix="/api")

    # Mount WebSocket router at the root level (so path is /ws/monitor)
    from app.api.endpoints.websocket import router as ws_router
    application.include_router(ws_router)

    return application


app = create_application()
