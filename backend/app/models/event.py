"""
TrackingEvent ORM Model — Milestone 6
======================================
Stores raw computer-vision detection/tracking observations from video frames.
"""

import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, Dict, Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

if TYPE_CHECKING:
    from app.models.camera import Camera
    from app.models.session import ParkingSession
    from app.models.zone import ParkingZone


class TrackingEvent(Base):
    """
    Represents an atomic detection / tracking observation at a specific timestamp.
    """
    __tablename__ = "tracking_events"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True
    )
    session_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("parking_sessions.id", ondelete="CASCADE"), nullable=True, index=True
    )
    track_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    camera_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("cameras.id", ondelete="CASCADE"), nullable=False, index=True
    )
    zone_id: Mapped[Optional[str]] = mapped_column(
        String(64), ForeignKey("parking_zones.id", ondelete="SET NULL"), nullable=True, index=True
    )

    frame_index: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    frame_timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True
    )
    bbox: Mapped[Dict[str, int]] = mapped_column(
        JSON, nullable=False, doc="{'x1': int, 'y1': int, 'x2': int, 'y2': int}"
    )
    confidence: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationships
    session: Mapped[Optional["ParkingSession"]] = relationship(
        "ParkingSession", back_populates="tracking_events"
    )
    camera: Mapped["Camera"] = relationship("Camera", back_populates="tracking_events")
    zone: Mapped[Optional["ParkingZone"]] = relationship(
        "ParkingZone", back_populates="tracking_events"
    )

    def __repr__(self) -> str:
        return f"<TrackingEvent(id='{self.id}', track_id={self.track_id}, camera='{self.camera_id}')>"
