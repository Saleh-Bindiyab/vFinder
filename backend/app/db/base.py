"""
vFinder — SQLAlchemy Declarative Base & Models Package
======================================================
Imports Base and all ORM models so Base.metadata is fully populated for Alembic migrations.
"""

from app.db.base_class import Base

# Import all models for Alembic metadata discovery
from app.models.camera import Camera          # noqa: F401
from app.models.zone import ParkingZone       # noqa: F401
from app.models.vehicle import Vehicle        # noqa: F401
from app.models.session import ParkingSession  # noqa: F401
from app.models.event import TrackingEvent    # noqa: F401
