"""
ParkingZone Pydantic Schemas — Milestone 7
===========================================
Request and response schemas for parking zones and occupancy.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class ZoneBase(BaseModel):
    name: str = Field(..., examples=["Zone A - Slot 1"])
    camera_id: str = Field(..., examples=["cam_01"])
    polygon_coords: List[List[float]] = Field(
        ..., examples=[[[100.0, 300.0], [300.0, 300.0], [320.0, 500.0], [80.0, 500.0]]]
    )
    capacity: int = Field(1, ge=1)
    zone_type: str = Field("standard", examples=["standard"])  # standard, ev, handicap, reserved
    floor_number: int = Field(1, examples=[1])
    section: Optional[str] = Field("A", examples=["A"])
    extra_metadata: Dict[str, Any] = Field(default_factory=dict)


class ZoneCreate(ZoneBase):
    id: str = Field(..., examples=["zone_a1"])


class ZoneUpdate(BaseModel):
    name: Optional[str] = None
    camera_id: Optional[str] = None
    polygon_coords: Optional[List[List[float]]] = None
    capacity: Optional[int] = None
    zone_type: Optional[str] = None
    floor_number: Optional[int] = None
    section: Optional[str] = None
    is_occupied: Optional[bool] = None
    extra_metadata: Optional[Dict[str, Any]] = None


class ZoneResponse(ZoneBase):
    id: str
    is_occupied: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ZoneOccupancyResponse(BaseModel):
    zone_id: str
    name: str
    is_occupied: bool
    zone_type: str
    camera_id: str
    active_vehicle_plate: Optional[str] = None
    active_session_id: Optional[str] = None
