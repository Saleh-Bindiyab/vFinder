"""
Vehicle ORM Model — Milestone 6
================================
Represents a vehicle identified by license plate or track history.
"""

import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base_class import Base

if TYPE_CHECKING:
    from app.models.session import ParkingSession


class Vehicle(Base):
    """
    Represents a recognized vehicle in the parking system.
    """
    __tablename__ = "vehicles"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4()), index=True
    )
    plate_number: Mapped[Optional[str]] = mapped_column(
        String(32), unique=True, nullable=True, index=True
    )
    vehicle_type: Mapped[str] = mapped_column(
        String(32), default="car", nullable=False, index=True
    )  # car, truck, motorcycle, bus
    color: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    make_model: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    first_seen: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    last_seen: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, index=True, doc="True if vehicle is currently inside facility"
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
    sessions: Mapped[List["ParkingSession"]] = relationship(
        "ParkingSession", back_populates="vehicle", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Vehicle(id='{self.id}', plate='{self.plate_number}', type='{self.vehicle_type}')>"
