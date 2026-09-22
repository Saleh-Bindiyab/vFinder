"""
Camera Pydantic Schemas — Milestone 7
=====================================
Request and response schemas for camera resources.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class CameraBase(BaseModel):
    name: str = Field(..., examples=["North Gate Camera"])
    location: str = Field(..., examples=["North Lot, Pole #4"])
    stream_url: str = Field(..., examples=["rtsp://192.168.1.50:554/live"])
    fps: float = Field(30.0, ge=1.0)
    resolution: Optional[str] = Field("1280x720", examples=["1280x720"])
    is_active: bool = True


class CameraCreate(CameraBase):
    id: str = Field(..., examples=["cam_01"])


class CameraUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    stream_url: Optional[str] = None
    fps: Optional[float] = None
    resolution: Optional[str] = None
    is_active: Optional[bool] = None


class CameraResponse(CameraBase):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
