"""
vFinder — Structured Logging Configuration
==========================================
Configures Python's standard logging with a consistent format.
Call `configure_logging()` once at application startup.
"""

import logging
import sys
from typing import Optional


def configure_logging(level: Optional[str] = None) -> None:
    """
    Configure root logger with a consistent format.

    Args:
        level: Override log level string (e.g. "DEBUG"). Defaults to
               the LOG_LEVEL environment variable or "INFO".
    """
    # Delay import to avoid circular dependency with config
    from app.core.config import settings

    log_level_str = level or settings.LOG_LEVEL
    numeric_level = getattr(logging, log_level_str.upper(), logging.INFO)

    log_format = (
        "%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s"
    )
    date_format = "%Y-%m-%d %H:%M:%S"

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(numeric_level)
    handler.setFormatter(logging.Formatter(log_format, datefmt=date_format))

    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)
    # Remove existing handlers to avoid duplicate output
    root_logger.handlers.clear()
    root_logger.addHandler(handler)

    # Suppress noisy third-party loggers
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
