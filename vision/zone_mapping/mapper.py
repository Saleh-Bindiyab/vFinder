"""
Zone Mapper Module — Milestone 5
================================
Maps detected/tracked vehicles to defined 2D parking zones based on
ground-contact anchor points within camera frames.
"""

import json
import logging
import os
from typing import Any, Dict, List, Optional, Tuple, Union

from vision.detection.datatypes import BoundingBox
from vision.tracking.datatypes import Track
from .datatypes import Zone, ZoneAssignment
from .geometry import point_in_polygon

logger = logging.getLogger(__name__)


class ZoneMapper:
    """
    Manages parking zones and evaluates spatial containment for vehicle tracks.
    """

    def __init__(self, zones: Optional[List[Zone]] = None):
        """
        Args:
            zones: Optional initial list of Zone objects.
        """
        self._zones: Dict[str, Zone] = {}
        if zones:
            for zone in zones:
                self.add_zone(zone)

    def add_zone(self, zone: Zone) -> None:
        """Register a new parking zone."""
        self._zones[zone.zone_id] = zone
        logger.debug(f"Added zone '{zone.name}' (id: {zone.zone_id}) for camera: {zone.camera_id}")

    def remove_zone(self, zone_id: str) -> bool:
        """Remove a parking zone by ID. Returns True if removed."""
        if zone_id in self._zones:
            del self._zones[zone_id]
            return True
        return False

    def get_zone(self, zone_id: str) -> Optional[Zone]:
        """Retrieve a zone by its ID."""
        return self._zones.get(zone_id)

    def list_zones(self, camera_id: Optional[str] = None) -> List[Zone]:
        """
        List all registered zones, optionally filtered by camera_id.
        """
        if camera_id is None:
            return list(self._zones.values())
        return [z for z in self._zones.values() if z.camera_id is None or z.camera_id == camera_id]

    @staticmethod
    def get_anchor_point(bbox: BoundingBox, anchor: str = "bottom_center") -> Tuple[int, int]:
        """
        Compute an anchor coordinate from a bounding box.

        Args:
            bbox: BoundingBox instance.
            anchor: Anchor mode ('bottom_center', 'center', 'top_center').

        Returns:
            (x, y) anchor pixel coordinate.
        """
        cx = (bbox.x1 + bbox.x2) // 2
        if anchor == "bottom_center":
            return (cx, bbox.y2)
        elif anchor == "top_center":
            return (cx, bbox.y1)
        elif anchor == "center":
            cy = (bbox.y1 + bbox.y2) // 2
            return (cx, cy)
        else:
            raise ValueError(f"Unknown anchor mode '{anchor}'. Choose from 'bottom_center', 'center', 'top_center'.")

    def map_point(
        self,
        point: Tuple[float, float],
        camera_id: Optional[str] = None
    ) -> Optional[Zone]:
        """
        Find the zone containing the specified (x, y) point.

        Args:
            point: (x, y) coordinates.
            camera_id: Optional camera ID to restrict search.

        Returns:
            The containing Zone, or None if the point lies outside all zones.
        """
        candidate_zones = self.list_zones(camera_id=camera_id)
        for zone in candidate_zones:
            if point_in_polygon(point, zone.polygon):
                return zone
        return None

    def map_track(
        self,
        track: Union[Track, BoundingBox],
        camera_id: Optional[str] = None,
        anchor: str = "bottom_center"
    ) -> ZoneAssignment:
        """
        Map a single vehicle track or bounding box to its parking zone.

        Args:
            track: Track instance or BoundingBox.
            camera_id: Camera identifier where the frame originated.
            anchor: Anchor point strategy ('bottom_center' recommended for vehicles).

        Returns:
            ZoneAssignment containing zone assignment details.
        """
        if isinstance(track, Track):
            bbox = track.bbox
            track_id = track.track_id
            conf = track.confidence
        else:
            bbox = track
            track_id = -1
            conf = 1.0

        anchor_pt = self.get_anchor_point(bbox, anchor=anchor)
        matched_zone = self.map_point(anchor_pt, camera_id=camera_id)

        if matched_zone is not None:
            return ZoneAssignment(
                track_id=track_id,
                zone_id=matched_zone.zone_id,
                zone_name=matched_zone.name,
                anchor_point=anchor_pt,
                camera_id=camera_id,
                is_assigned=True,
                confidence=conf
            )
        else:
            return ZoneAssignment(
                track_id=track_id,
                zone_id=None,
                zone_name=None,
                anchor_point=anchor_pt,
                camera_id=camera_id,
                is_assigned=False,
                confidence=conf
            )

    def map_tracks(
        self,
        tracks: List[Track],
        camera_id: Optional[str] = None,
        anchor: str = "bottom_center"
    ) -> List[ZoneAssignment]:
        """
        Map a list of tracks to parking zones.

        Returns:
            List of ZoneAssignment results.
        """
        return [self.map_track(t, camera_id=camera_id, anchor=anchor) for t in tracks]

    def get_occupancy(
        self,
        tracks: List[Track],
        camera_id: Optional[str] = None,
        anchor: str = "bottom_center"
    ) -> Dict[str, int]:
        """
        Calculate the current occupancy count for each registered zone.

        Args:
            tracks: Currently active vehicle tracks in the scene.
            camera_id: Optional camera ID filter.
            anchor: Anchor point strategy.

        Returns:
            Dict mapping zone_id -> number of parked vehicles.
        """
        zones = self.list_zones(camera_id=camera_id)
        occupancy = {z.zone_id: 0 for z in zones}

        assignments = self.map_tracks(tracks, camera_id=camera_id, anchor=anchor)
        for assignment in assignments:
            if assignment.has_zone and assignment.zone_id in occupancy:
                occupancy[assignment.zone_id] += 1

        return occupancy

    def to_dict(self) -> Dict[str, Any]:
        """Serialize all zones to a dictionary."""
        return {
            "zones": [z.to_dict() for z in self._zones.values()]
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ZoneMapper":
        """Construct a ZoneMapper from a dictionary representation."""
        zones = [Zone.from_dict(z) for z in data.get("zones", [])]
        return cls(zones=zones)

    def save_to_json(self, filepath: str) -> None:
        """Save zone definitions to a JSON file."""
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load_from_json(cls, filepath: str) -> "ZoneMapper":
        """Load zone definitions from a JSON file."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Zone config file not found: {filepath}")
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        return cls.from_dict(data)
