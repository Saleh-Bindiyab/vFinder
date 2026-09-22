"""
vFinder — Declarative Base Class
================================
Base class for all SQLAlchemy ORM models.
Separated to avoid circular imports between app.db.base and app.models.*.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all vFinder ORM models."""
    pass
