"""
ParkingSession Pydantic Schemas — Milestone 7
=============================================
Request and response schemas for parking sessions and tracking events.
"""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.camera import CameraResponse
from app.schemas.vehicle import VehicleResponse
from app.schemas.zone import ZoneResponse


class SessionBase(BaseModel):
    vehicle_id: str
    camera_id: str
    zone_id: Optional[str] = None
    track_id: Optional[int] = None
    status: str = Field("active", examples=["active"])
    confidence: float = Field(1.0, ge=0.0, le=1.0)
    last_anchor_point: Optional[List[int]] = None


class SessionCreate(SessionBase):
    entry_time: Optional[datetime] = None


class SessionUpdate(BaseModel):
    zone_id: Optional[str] = None
    status: Optional[str] = None
    exit_time: Optional[datetime] = None
    confidence: Optional[float] = None
    last_anchor_point: Optional[List[int]] = None


class SessionResponse(SessionBase):
    id: str
    entry_time: datetime
    exit_time: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SessionDetailResponse(SessionResponse):
    vehicle: VehicleResponse
    zone: Optional[ZoneResponse] = None
    camera: CameraResponse

    model_config = ConfigDict(from_attributes=True)


class TrackingEventResponse(BaseModel):
    id: str
    session_id: Optional[str]
    track_id: int
    camera_id: str
    zone_id: Optional[str]
    frame_index: Optional[int]
    frame_timestamp: datetime
    bbox: Dict[str, int]
    confidence: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TrackObservationRequest(BaseModel):
    """Payload for ingesting real-time track observations from the vision pipeline."""
    camera_id: str
    track_id: int
    bbox: Dict[str, int]
    zone_id: Optional[str] = None
    anchor_point: Optional[List[int]] = None
    plate_number: Optional[str] = None
    vehicle_type: str = "car"
    confidence: float = 1.0
    frame_index: Optional[int] = None
    frame_timestamp: Optional[datetime] = None


class ActivePinResponse(BaseModel):
    """Lightweight vehicle pin for the parking map — active sessions only."""
    session_id: str
    vehicle_id: str
    plate_number: Optional[str] = None
    vehicle_type: str
    camera_id: str
    zone_id: Optional[str] = None
    anchor_point: Optional[List[int]] = None

    model_config = ConfigDict(from_attributes=True)
