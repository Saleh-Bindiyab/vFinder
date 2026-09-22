"""
Camera ORM Model — Milestone 6
===============================
Represents a CCTV or IP video camera registered in the parking system.
"""

from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, DateTime, Float, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

if TYPE_CHECKING:
    from app.models.event import TrackingEvent
    from app.models.session import ParkingSession
    from app.models.zone import ParkingZone


class Camera(Base):
    """
    Represents an active video feed / camera device.
    """
    __tablename__ = "cameras"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    location: Mapped[str] = mapped_column(String(256), nullable=False)
    stream_url: Mapped[str] = mapped_column(String(512), nullable=False)
    fps: Mapped[float] = mapped_column(Float, default=30.0)
    resolution: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)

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
    zones: Mapped[List["ParkingZone"]] = relationship(
        "ParkingZone", back_populates="camera", cascade="all, delete-orphan"
    )
    sessions: Mapped[List["ParkingSession"]] = relationship(
        "ParkingSession", back_populates="camera"
    )
    tracking_events: Mapped[List["TrackingEvent"]] = relationship(
        "TrackingEvent", back_populates="camera", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Camera(id='{self.id}', name='{self.name}', active={self.is_active})>"
