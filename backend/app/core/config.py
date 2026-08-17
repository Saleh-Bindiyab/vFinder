"""
vFinder — Centralised Application Configuration
================================================
All runtime configuration is loaded from environment variables.
Never hardcode secrets — use .env (development) or secrets management
(production).

Usage:
    from app.core.config import settings
    print(settings.DATABASE_URL)
"""

from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    Pydantic-Settings automatically reads from:
      1. Environment variables
      2. .env file (if present)
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ───────────────────────────────────────────────────────────
    APP_NAME: str = "vFinder API"
    APP_VERSION: str = "0.1.0"
    APP_ENV: str = "development"

    # ── Backend Server ────────────────────────────────────────────────────────
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    SECRET_KEY: str = "change-me-to-a-random-secret"

    # ── Database ──────────────────────────────────────────────────────────────
    DATABASE_URL: str = (
        "postgresql://vfinder_user:vfinder_pass@localhost:5432/vfinder"
    )

    # ── CORS ─────────────────────────────────────────────────────────────────
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse comma-separated CORS origins into a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    # ── Logging ───────────────────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"

    # ── Computer Vision (Milestone 3+) ────────────────────────────────────────
    YOLO_MODEL_PATH: str = "models/yolov8n.pt"
    CONFIDENCE_THRESHOLD: float = 0.5
    TRACKER_CONFIG: str = "vision/tracking/bytetrack.yaml"

    # ── ANPR (Milestone 8+) ────────────────────────────────────────────────────
    ANPR_ENABLED: bool = False
    OCR_ENGINE: str = "easyocr"


# Singleton settings instance — import this throughout the application
settings = Settings()
