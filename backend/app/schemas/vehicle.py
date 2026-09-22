"""
Vehicle Pydantic Schemas — Milestone 7
======================================
Request and response schemas for vehicle resources.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class VehicleBase(BaseModel):
    plate_number: Optional[str] = Field(None, examples=["MH12AB1234"])
    vehicle_type: str = Field("car", examples=["car"])
    color: Optional[str] = Field(None, examples=["White"])
    make_model: Optional[str] = Field(None, examples=["Tesla Model 3"])


class VehicleCreate(VehicleBase):
    is_active: bool = True


class VehicleUpdate(BaseModel):
    plate_number: Optional[str] = None
    vehicle_type: Optional[str] = None
    color: Optional[str] = None
    make_model: Optional[str] = None
    is_active: Optional[bool] = None


class VehicleResponse(VehicleBase):
    id: str
    is_active: bool
    first_seen: datetime
    last_seen: datetime
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VehicleLookupResponse(VehicleResponse):
    """Extended vehicle response containing current active session location."""
    active_session_id: Optional[str] = None
    current_zone_id: Optional[str] = None
    current_camera_id: Optional[str] = None
    last_anchor_point: Optional[list[int]] = None

