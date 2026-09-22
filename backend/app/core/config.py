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
    DATABASE_URL: str = "sqlite:///./vfinder.db"

    # ── CORS ─────────────────────────────────────────────────────────────────
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:5174,http://localhost:3000,http://127.0.0.1:5173,http://127.0.0.1:5174"

    @property
    def cors_origins_list(self) -> List[str]:
        """Parse comma-separated CORS origins into a list."""
        if self.APP_ENV == "development":
            return ["*"]
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    # ── Logging ───────────────────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"

    # ── Computer Vision (Milestone 3+) ────────────────────────────────────────
    YOLO_MODEL_PATH: str = "models/yolov8n.pt"
    CONFIDENCE_THRESHOLD: float = 0.5
    TRACKER_CONFIG: str = "vision/tracking/bytetrack.yaml"

    # ── ANPR (Milestone 8+) ────────────────────────────────────────────────────
    ANPR_ENABLED: bool = False
    OCR_ENGINE: str = "easyocr"               # "easyocr" | "paddleocr"
    ANPR_MIN_CONFIDENCE: float = 0.65         # Minimum score to accept a plate read
    ANPR_LOCK_CONFIDENCE: float = 0.85        # Score at which a track plate is locked
    ANPR_OCR_INTERVAL: int = 10              # Frames between OCR attempts per track
    ANPR_GPU_ENABLED: bool = False            # Enable CUDA acceleration in EasyOCR
    ANPR_CROP_PADDING_PCT: float = 0.10      # Padding fraction added around vehicle crop


# Singleton settings instance — import this throughout the application
settings = Settings()
