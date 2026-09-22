"""
ParkingZone ORM Model — Milestone 6
====================================
Represents a designated 2D polygon parking zone or bay visible to a camera.
"""

from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, Dict, List, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

if TYPE_CHECKING:
    from app.models.camera import Camera
    from app.models.event import TrackingEvent
    from app.models.session import ParkingSession


class ParkingZone(Base):
    """
    Represents a specific named parking zone or slot polygon.
    """
    __tablename__ = "parking_zones"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    camera_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("cameras.id", ondelete="CASCADE"), nullable=False, index=True
    )
    polygon_coords: Mapped[List[List[float]]] = mapped_column(
        JSON, nullable=False, doc="List of [x, y] coordinates defining polygon"
    )
    capacity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    zone_type: Mapped[str] = mapped_column(
        String(32), default="standard", nullable=False, index=True
    )  # standard, ev, handicap, reserved, loading
    floor_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    section: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    is_occupied: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    extra_metadata: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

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
    camera: Mapped["Camera"] = relationship("Camera", back_populates="zones")
    sessions: Mapped[List["ParkingSession"]] = relationship(
        "ParkingSession", back_populates="zone"
    )
    tracking_events: Mapped[List["TrackingEvent"]] = relationship(
        "TrackingEvent", back_populates="zone"
    )

    def __repr__(self) -> str:
        return f"<ParkingZone(id='{self.id}', name='{self.name}', type='{self.zone_type}')>"
