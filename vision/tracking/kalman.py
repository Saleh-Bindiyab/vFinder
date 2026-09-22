"""
Kalman Filter for Bounding Box Tracking
=======================================
Implements an 8-dimensional Kalman filter for estimating 2D bounding box
motion states [center_x, center_y, aspect_ratio, height, vx, vy, va, vh].
"""

from typing import Tuple
import numpy as np


class KalmanFilter:
    """
    An 8-dimensional Kalman filter for tracking bounding boxes in image space.

    The 8-dimensional state space is:
        x, y, a, h, vx, vy, va, vh

    where (x, y) is the bounding box center position, a is the aspect ratio (width / height),
    and h is the height. Bounding box coordinates are given in pixel units.
    """

    def __init__(self):
        ndim = 4
        dt = 1.0

        # State transition matrix (8x8)
        self._motion_mat = np.eye(2 * ndim, 2 * ndim)
        for i in range(ndim):
            self._motion_mat[i, ndim + i] = dt

        # Measurement projection matrix (4x8)
        self._update_mat = np.eye(ndim, 2 * ndim)

        # Motion and measurement noise uncertainty weights
        self._std_weight_position = 1.0 / 20
        self._std_weight_velocity = 1.0 / 160

    def initiate(self, measurement: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Create track from unassociated measurement.

        Args:
            measurement: Bounding box coordinates (x, y, a, h) with center position (x, y),
                         aspect ratio a, and height h.

        Returns:
            mean: The 8-dimensional initial state vector.
            covariance: The 8x8 initial state covariance matrix.
        """
        mean_pos = measurement
        mean_vel = np.zeros_like(mean_pos)
        mean = np.r_[mean_pos, mean_vel]

        std = [
            2 * self._std_weight_position * measurement[3],
            2 * self._std_weight_position * measurement[3],
            1e-2,
            2 * self._std_weight_position * measurement[3],
            10 * self._std_weight_velocity * measurement[3],
            10 * self._std_weight_velocity * measurement[3],
            1e-5,
            10 * self._std_weight_velocity * measurement[3]
        ]
        covariance = np.diag(np.square(std))
        return mean, covariance

    def predict(self, mean: np.ndarray, covariance: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Run Kalman filter prediction step.

        Args:
            mean: The 8-dimensional state mean vector at step t-1.
            covariance: The 8x8 state covariance matrix at step t-1.

        Returns:
            mean: The 8-dimensional predicted state vector at step t.
            covariance: The 8x8 predicted state covariance matrix at step t.
        """
        std_pos = [
            self._std_weight_position * mean[3],
            self._std_weight_position * mean[3],
            1e-2,
            self._std_weight_position * mean[3]
        ]
        std_vel = [
            self._std_weight_velocity * mean[3],
            self._std_weight_velocity * mean[3],
            1e-5,
            self._std_weight_velocity * mean[3]
        ]
        motion_cov = np.diag(np.square(np.r_[std_pos, std_vel]))

        mean = np.dot(self._motion_mat, mean)
        covariance = np.linalg.multi_dot((
            self._motion_mat, covariance, self._motion_mat.T
        )) + motion_cov

        return mean, covariance

    def project(self, mean: np.ndarray, covariance: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Project state distribution to measurement space.

        Args:
            mean: The 8-dimensional state mean vector.
            covariance: The 8x8 state covariance matrix.

        Returns:
            mean: Projected 4-dimensional measurement mean vector.
            covariance: Projected 4x4 measurement covariance matrix.
        """
        std = [
            self._std_weight_position * mean[3],
            self._std_weight_position * mean[3],
            1e-1,
            self._std_weight_position * mean[3]
        ]
        innovation_cov = np.diag(np.square(std))

        mean = np.dot(self._update_mat, mean)
        covariance = np.linalg.multi_dot((
            self._update_mat, covariance, self._update_mat.T
        )) + innovation_cov
        return mean, covariance

    def update(self, mean: np.ndarray, covariance: np.ndarray, measurement: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Run Kalman filter correction / update step.

        Args:
            mean: The 8-dimensional predicted state vector.
            covariance: The 8x8 predicted state covariance matrix.
            measurement: 4-dimensional measurement vector (x, y, a, h).

        Returns:
            mean: Updated 8-dimensional state vector.
            covariance: Updated 8x8 state covariance matrix.
        """
        projected_mean, projected_cov = self.project(mean, covariance)

        # Innovation (Kalman gain K = P * H^T * S^-1)
        chol_factor, lower = self._cholesky(projected_cov)
        kalman_gain = np.linalg.solve(
            projected_cov,
            np.dot(covariance, self._update_mat.T).T
        ).T

        innovation = measurement - projected_mean
        new_mean = mean + np.dot(kalman_gain, innovation)
        new_covariance = covariance - np.linalg.multi_dot((
            kalman_gain, projected_cov, kalman_gain.T
        ))
        return new_mean, new_covariance

    @staticmethod
    def _cholesky(matrix: np.ndarray) -> Tuple[np.ndarray, bool]:
        """Perform Cholesky decomposition safely with jitter fallback."""
        try:
            return np.linalg.cholesky(matrix), True
        except np.linalg.LinAlgError:
            jitter = np.eye(matrix.shape[0]) * 1e-6
            return np.linalg.cholesky(matrix + jitter), True
