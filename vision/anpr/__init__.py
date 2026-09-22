"""
ANPR Package — Milestone 8
============================
Automatic Number Plate Recognition module.

Public API:
    ANPREngine     — Main processor: crop → OCR → clean → PlateDetection
    PlateDetection — Single plate read result
    ANPRResult     — Batch result for one processed frame
"""

from vision.anpr.datatypes import ANPRResult, PlateDetection
from vision.anpr.engine import ANPREngine

__all__ = [
    "ANPREngine",
    "PlateDetection",
    "ANPRResult",
]
