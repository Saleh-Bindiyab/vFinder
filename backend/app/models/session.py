"""
ParkingSession ORM Model — Milestone 6
======================================
Represents an individual vehicle parking stay from entry to exit.
"""

import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

if TYPE_CHECKING:
    from app.models.camera import Camera
    from app.models.event import TrackingEvent
    from app.models.vehicle import Vehicle
    from app.models.zone import ParkingZone


class ParkingSession(Base):
    """
    Represents a specific parking stay from entry to exit.
    """
    __tablename__ = "parking_sessions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True
    )
    vehicle_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("vehicles.id", ondelete="CASCADE"), nullable=False, index=True
    )
    zone_id: Mapped[Optional[str]] = mapped_column(
        String(64), ForeignKey("parking_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )
    camera_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("cameras.id", ondelete="CASCADE"), nullable=False, index=True
    )
    track_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)

    entry_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True
    )
    exit_time: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        index=True
    )
    status: Mapped[str] = mapped_column(
        String(32), default="active", nullable=False, index=True
    )  # active, completed, lost
    confidence: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    last_anchor_point: Mapped[Optional[List[int]]] = mapped_column(
        JSON, nullable=True, doc="[x, y] ground-contact anchor coordinates"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    vehicle: Mapped["Vehicle"] = relationship("Vehicle", back_populates="sessions")
    zone: Mapped[Optional["ParkingZone"]] = relationship("ParkingZone", back_populates="sessions")
    camera: Mapped["Camera"] = relationship("Camera", back_populates="sessions")
    tracking_events: Mapped[List["TrackingEvent"]] = relationship(
        "TrackingEvent", back_populates="session", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<ParkingSession(id='{self.id}', vehicle='{self.vehicle_id}', zone='{self.zone_id}', status='{self.status}')>"
