"""
vFinder — Database Session Factory
=====================================
Provides SQLAlchemy engine and session management.
The database schema (tables) will be created in Milestone 6.
This module only establishes the connection infrastructure.
"""

import logging
from typing import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings

logger = logging.getLogger(__name__)

# ── Engine ────────────────────────────────────────────────────────────────────
# ── Engine ────────────────────────────────────────────────────────────────────
_db_url = settings.DATABASE_URL
_is_sqlite = _db_url.startswith("sqlite")
_pool_kwargs = (
    {}
    if _is_sqlite
    else {
        "pool_size": 5,
        "max_overflow": 10,
    }
)
engine = create_engine(
    _db_url,
    pool_pre_ping=not _is_sqlite,  # SQLite doesn't support pre-ping
    echo=settings.APP_ENV == "development",
    **_pool_kwargs,
)

# ── Session factory ────────────────────────────────────────────────────────────
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)


def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency that yields a database session and ensures
    it is closed after each request, even if an exception occurs.

    Usage:
        @router.get("/example")
        def example(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_db_connection() -> bool:
    """
    Verify that the database is reachable.

    Returns:
        True if the connection succeeds, False otherwise.
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Database connection verified.")
        return True
    except Exception as exc:
        logger.error("Database connection failed: %s", exc)
        return False
