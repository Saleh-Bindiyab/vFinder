"""
Geometry Utilities for Parking Zone Mapping
===========================================
Implements fast 2D point-in-polygon tests (ray casting & OpenCV acceleration),
polygon centroid calculations, and geometric helpers.
"""

from typing import List, Tuple
import numpy as np

try:
    import cv2
    _HAS_CV2 = True
except ImportError:
    _HAS_CV2 = False


def point_in_polygon(
    point: Tuple[float, float],
    polygon: List[Tuple[float, float]],
    include_edge: bool = True
) -> bool:
    """
    Determine if a 2D point (x, y) lies inside a polygon using ray casting.
    
    Args:
        point: Coordinates (x, y) of the test point.
        polygon: List of (x, y) vertices defining the closed polygon.
        include_edge: If True, points lying directly on an edge or vertex return True.

    Returns:
        True if the point is inside or on the boundary of the polygon.
    """
    if len(polygon) < 3:
        return False

    x, y = float(point[0]), float(point[1])
    n = len(polygon)

    # Check bounding box early exit
    min_x = min(p[0] for p in polygon)
    max_x = max(p[0] for p in polygon)
    min_y = min(p[1] for p in polygon)
    max_y = max(p[1] for p in polygon)

    if x < min_x or x > max_x or y < min_y or y > max_y:
        return False

    if _HAS_CV2:
        pts = np.array(polygon, dtype=np.float32)
        # cv2.pointPolygonTest returns: > 0 (inside), 0 (on edge), < 0 (outside)
        dist = cv2.pointPolygonTest(pts, (x, y), measureDist=False)
        if include_edge:
            return dist >= 0
        return dist > 0

    # Ray-casting algorithm (even-odd rule)
    inside = False
    p1x, p1y = polygon[0]

    for i in range(1, n + 1):
        p2x, p2y = polygon[i % n]

        # Check if point is on horizontal edge
        if p1y == p2y == y and min(p1x, p2x) <= x <= max(p1x, p2x):
            return include_edge

        # Ray casting
        if min(p1y, p2y) < y <= max(p1y, p2y):
            if x <= max(p1x, p2x):
                if p1y != p2y:
                    x_inters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                if p1x == p2x or x <= x_inters:
                    inside = not inside

        p1x, p1y = p2x, p2y

    return inside


def polygon_area(polygon: List[Tuple[float, float]]) -> float:
    """
    Calculates the 2D area of a polygon using the Shoelace formula.
    """
    n = len(polygon)
    if n < 3:
        return 0.0

    area = 0.0
    for i in range(n):
        j = (i + 1) % n
        area += polygon[i][0] * polygon[j][1]
        area -= polygon[j][0] * polygon[i][1]
    return abs(area) / 2.0


def polygon_centroid(polygon: List[Tuple[float, float]]) -> Tuple[float, float]:
    """
    Computes the geometric centroid (center of mass) of a polygon.
    """
    n = len(polygon)
    if n < 3:
        raise ValueError("Polygon must have at least 3 vertices")

    area = 0.0
    cx = 0.0
    cy = 0.0

    for i in range(n):
        j = (i + 1) % n
        factor = (polygon[i][0] * polygon[j][1] - polygon[j][0] * polygon[i][1])
        area += factor
        cx += (polygon[i][0] + polygon[j][0]) * factor
        cy += (polygon[i][1] + polygon[j][1]) * factor

    area *= 0.5
    if abs(area) < 1e-6:
        # Fallback to simple mean of vertices if polygon is degenerate
        return (
            sum(p[0] for p in polygon) / n,
            sum(p[1] for p in polygon) / n
        )

    cx /= (6.0 * area)
    cy /= (6.0 * area)
    return (cx, cy)
