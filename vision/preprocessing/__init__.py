"""
Video Preprocessing Module — Milestone 2
=========================================
Contains OpenCV frame capture and preprocessing utilities.
"""

from .video_source import VideoSource
from .preprocessor import FramePreprocessor

__all__ = ["VideoSource", "FramePreprocessor"]
