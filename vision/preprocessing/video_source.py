"""
Video Source Module
===================
Provides a wrapper around cv2.VideoCapture to handle different types
of video streams (files, webcams, RTSP) with framerate control.
"""

import time
import logging
from typing import Iterator, Optional, Tuple, Union

import cv2
import numpy as np

logger = logging.getLogger(__name__)


class VideoSource:
    """
    Handles reading frames from a video file, webcam, or RTSP stream.
    Includes logic to skip frames to achieve a target FPS.
    """

    def __init__(
        self,
        source: Union[str, int],
        target_fps: Optional[float] = None
    ):
        """
        Args:
            source: Path to video file, RTSP URL, or webcam ID (int).
            target_fps: Desired processing frame rate. If None, processes as fast as possible (or original FPS for files).
        """
        self.source = source
        self.target_fps = target_fps
        self.cap = cv2.VideoCapture(source)

        if not self.cap.isOpened():
            raise ValueError(f"Failed to open video source: {source}")

        self.original_fps = self.cap.get(cv2.CAP_PROP_FPS)
        if self.original_fps <= 0 or np.isnan(self.original_fps):
             self.original_fps = 30.0 # Fallback for some streams

        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        logger.info(
            "Opened video source '%s': %dx%d @ %.2f FPS",
            source, self.width, self.height, self.original_fps
        )

    def generate_frames(self) -> Iterator[Tuple[int, np.ndarray]]:
        """
        Yields frames from the video source.
        Controls the frame rate if target_fps is set.

        Yields:
            Tuple of (frame_index, frame_bgr_array)
        """
        frame_idx = -1
        frame_interval = 1.0 / self.target_fps if self.target_fps else 0
        last_frame_time = time.time() - frame_interval # Force first frame

        while True:
            ret, frame = self.cap.read()
            if not ret:
                logger.info("End of video stream reached.")
                break
            
            frame_idx += 1

            if self.target_fps:
                # Basic frame skipping for live/recorded streams to match target FPS
                # For video files, this might process faster than real-time if we just skip based on index.
                # A robust approach for recorded files is skipping based on frame_idx and original_fps.
                expected_interval = 1.0 / self.target_fps
                time_in_video = frame_idx / self.original_fps
                
                # If we want 10 fps from a 30 fps video, we take every 3rd frame.
                # More generally:
                if (frame_idx % max(1, int(self.original_fps / self.target_fps))) != 0:
                    continue

            yield frame_idx, frame

    def release(self):
        """Release the video capture resource."""
        if self.cap.isOpened():
            self.cap.release()
            logger.info("Video source released.")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
