"""
Matching & Association Utilities for ByteTrack
==============================================
Calculates IoU cost matrices and performs bipartite matching between
active tracks and incoming frame detections.
"""

from typing import List, Tuple
import numpy as np

try:
    from scipy.optimize import linear_sum_assignment
    _HAS_SCIPY = True
except ImportError:
    _HAS_SCIPY = False


def bbox_ious(atlbrs: np.ndarray, btlbrs: np.ndarray) -> np.ndarray:
    """
    Compute pairwise Intersection-over-Union (IoU) between two sets of bounding boxes.

    Args:
        atlbrs: Array of shape (N, 4) in [x1, y1, x2, y2] format.
        btlbrs: Array of shape (M, 4) in [x1, y1, x2, y2] format.

    Returns:
        ious: Matrix of shape (N, M) with pairwise IoU values in [0.0, 1.0].
    """
    ious = np.zeros((len(atlbrs), len(btlbrs)), dtype=np.float32)
    if ious.size == 0:
        return ious

    atlbrs = np.ascontiguousarray(atlbrs, dtype=np.float32)
    btlbrs = np.ascontiguousarray(btlbrs, dtype=np.float32)

    # Compute areas
    area_a = (atlbrs[:, 2] - atlbrs[:, 0]) * (atlbrs[:, 3] - atlbrs[:, 1])
    area_b = (btlbrs[:, 2] - btlbrs[:, 0]) * (btlbrs[:, 3] - btlbrs[:, 1])

    for i in range(len(atlbrs)):
        x1 = np.maximum(atlbrs[i, 0], btlbrs[:, 0])
        y1 = np.maximum(atlbrs[i, 1], btlbrs[:, 1])
        x2 = np.minimum(atlbrs[i, 2], btlbrs[:, 2])
        y2 = np.minimum(atlbrs[i, 3], btlbrs[:, 3])

        w = np.maximum(0.0, x2 - x1)
        h = np.maximum(0.0, y2 - y1)
        intersection = w * h

        union = area_a[i] + area_b - intersection
        ious[i, :] = np.where(union > 0, intersection / np.maximum(union, 1e-6), 0.0)

    return ious


def iou_distance(atlbrs: np.ndarray, btlbrs: np.ndarray) -> np.ndarray:
    """
    Calculates cost distance matrix (1 - IoU) between two sets of boxes.

    Args:
        atlbrs: Array of shape (N, 4).
        btlbrs: Array of shape (M, 4).

    Returns:
        cost_matrix: Array of shape (N, M) with values in [0.0, 1.0].
    """
    ious = bbox_ious(atlbrs, btlbrs)
    cost_matrix = 1.0 - ious
    return cost_matrix


def linear_assignment(
    cost_matrix: np.ndarray,
    thresh: float
) -> Tuple[np.ndarray, List[int], List[int]]:
    """
    Perform linear sum assignment (Hungarian matching) on cost matrix.

    Args:
        cost_matrix: Cost matrix of shape (N, M).
        thresh: Maximum allowed cost for a valid match.

    Returns:
        matches: Array of shape (K, 2) where each row is (row_idx, col_idx).
        unmatched_a: Indices of unmatched rows.
        unmatched_b: Indices of unmatched cols.
    """
    if cost_matrix.size == 0:
        return (
            np.empty((0, 2), dtype=int),
            list(range(cost_matrix.shape[0])),
            list(range(cost_matrix.shape[1]))
        )

    if _HAS_SCIPY:
        row_ind, col_ind = linear_sum_assignment(cost_matrix)
    else:
        # Fast greedy bipartite matching fallback
        row_ind, col_ind = _greedy_assignment(cost_matrix)

    matches = []
    unmatched_a = list(range(cost_matrix.shape[0]))
    unmatched_b = list(range(cost_matrix.shape[1]))

    for r, c in zip(row_ind, col_ind):
        if cost_matrix[r, c] <= thresh:
            matches.append([r, c])
            if r in unmatched_a:
                unmatched_a.remove(r)
            if c in unmatched_b:
                unmatched_b.remove(c)

    if len(matches) == 0:
        matches_arr = np.empty((0, 2), dtype=int)
    else:
        matches_arr = np.asarray(matches, dtype=int)

    return matches_arr, unmatched_a, unmatched_b


def _greedy_assignment(cost_matrix: np.ndarray) -> Tuple[List[int], List[int]]:
    """
    Greedy assignment fallback when scipy is not installed.
    Matches the lowest cost pairs iteratively.
    """
    rows, cols = cost_matrix.shape
    matched_rows = set()
    matched_cols = set()
    row_ind = []
    col_ind = []

    # Flatten and sort indices by cost
    flat_indices = np.argsort(cost_matrix, axis=None)

    for idx in flat_indices:
        r = idx // cols
        c = idx % cols
        if r not in matched_rows and c not in matched_cols:
            matched_rows.add(r)
            matched_cols.add(c)
            row_ind.append(r)
            col_ind.append(c)
            if len(matched_rows) == min(rows, cols):
                break

    return row_ind, col_ind
