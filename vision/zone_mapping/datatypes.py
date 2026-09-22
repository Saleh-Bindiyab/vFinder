"""
Datatypes for Parking Zone Mapping — Milestone 5
================================================
Structured objects representing 2D geometric parking zones, zone assignments,
and parking slot metadata.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple


@dataclass
class Zone:
    """
    Represents a geometric parking zone/slot defined by a 2D polygon.
    """
    zone_id: str
    name: str
    polygon: List[Tuple[float, float]]
    camera_id: Optional[str] = None
    capacity: int = 1
    zone_type: str = "standard"  # standard, ev, handicap, reserved, loading
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if len(self.polygon) < 3:
            raise ValueError(f"A polygon must have at least 3 vertices, got {len(self.polygon)}")
        # Normalize polygon points to tuple of floats
        self.polygon = [(float(p[0]), float(p[1])) for p in self.polygon]

    def to_dict(self) -> Dict[str, Any]:
        """Serialize zone to dictionary."""
        return {
            "zone_id": self.zone_id,
            "name": self.name,
            "polygon": self.polygon,
            "camera_id": self.camera_id,
            "capacity": self.capacity,
            "zone_type": self.zone_type,
            "metadata": self.metadata
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Zone":
        """Deserialize zone from dictionary."""
        return cls(
            zone_id=data["zone_id"],
            name=data["name"],
            polygon=[(float(p[0]), float(p[1])) for p in data["polygon"]],
            camera_id=data.get("camera_id"),
            capacity=data.get("capacity", 1),
            zone_type=data.get("zone_type", "standard"),
            metadata=data.get("metadata", {})
        )


@dataclass
class ZoneAssignment:
    """
    Result of mapping a vehicle track to a parking zone.
    """
    track_id: int
    zone_id: Optional[str]
    zone_name: Optional[str]
    anchor_point: Tuple[int, int]
    camera_id: Optional[str] = None
    is_assigned: bool = True
    confidence: float = 1.0

    @property
    def has_zone(self) -> bool:
        """True if the vehicle was successfully assigned to a named zone."""
        return self.zone_id is not None
