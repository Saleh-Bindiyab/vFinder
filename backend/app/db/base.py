"""
vFinder — SQLAlchemy Declarative Base
======================================
All ORM models must inherit from `Base`.
Import models here so Alembic can auto-detect them for migrations.

Example:
    from app.db.base import Base

    class Vehicle(Base):
        __tablename__ = "vehicles"
        ...
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all vFinder ORM models."""
    pass


# ── Import ORM models here so Alembic can detect them ─────────────────────────
# (Milestone 6: uncomment as models are added)
# from app.models.vehicle import Vehicle      # noqa: F401
# from app.models.camera import Camera        # noqa: F401
# from app.models.zone import ParkingZone     # noqa: F401
# from app.models.session import ParkingSession  # noqa: F401
