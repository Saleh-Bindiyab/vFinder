"""
Parking Zone Mapping Module — Milestone 5
==========================================
Assigns detected and tracked vehicles to named 2D geometric parking zones
based on their ground contact position within camera frames.
"""

from .datatypes import Zone, ZoneAssignment
from .geometry import point_in_polygon, polygon_area, polygon_centroid
from .mapper import ZoneMapper

__all__ = [
    "Zone",
    "ZoneAssignment",
    "ZoneMapper",
    "point_in_polygon",
    "polygon_area",
    "polygon_centroid",
]
