"""
ANPR Crop Utilities — Milestone 8
===================================
Extracts and pre-processes vehicle regions from full frames for OCR input.

Processing pipeline per crop:
  1. Pad the bounding box by a configurable percentage.
  2. Clamp coordinates to image bounds.
  3. Convert BGR → Greyscale.
  4. Apply CLAHE (Contrast Limited Adaptive Histogram Equalization) to
     recover detail in shadows and bright spots (common in parking lots).
  5. Apply bilateral filter to smooth noise while preserving plate edges.
  6. Otsu's global thresholding for clean black-on-white / white-on-black
     binarization, which maximises OCR accuracy on standard plates.
"""

from typing import Optional, Tuple

import cv2
import numpy as np


def extract_vehicle_crop(
    frame: np.ndarray,
    bbox: dict,
    padding_pct: float = 0.10
) -> Optional[np.ndarray]:
    """
    Extract a padded sub-image from *frame* at the given bounding box.

    Args:
        frame:       Full BGR frame from the video source.
        bbox:        Dict with keys "x1", "y1", "x2", "y2" (integers, pixels).
        padding_pct: Fractional padding added to each side (0.10 = 10%).

    Returns:
        Cropped BGR NumPy array, or None if the bbox is degenerate.
    """
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = int(bbox["x1"]), int(bbox["y1"]), int(bbox["x2"]), int(bbox["y2"])

    # Validate box
    if x2 <= x1 or y2 <= y1:
        return None

    # Compute padding
    bw = x2 - x1
    bh = y2 - y1
    pad_x = int(bw * padding_pct)
    pad_y = int(bh * padding_pct)

    # Expand and clamp
    x1 = max(0, x1 - pad_x)
    y1 = max(0, y1 - pad_y)
    x2 = min(w, x2 + pad_x)
    y2 = min(h, y2 + pad_y)

    if x2 <= x1 or y2 <= y1:
        return None

    return frame[y1:y2, x1:x2].copy()


def preprocess_crop_for_ocr(
    crop: np.ndarray,
    target_height: Optional[int] = 640,
    use_otsu: bool = False
) -> np.ndarray:
    """
    Prepare a vehicle-crop image for EasyOCR input.
    """
    if crop is None or crop.size == 0:
        return np.zeros((128, 128), dtype=np.uint8)

    # --- Resize (Optional, disabled by default for full vehicles) ---
    h, w = crop.shape[:2]
    if target_height is not None and h > 0 and w > 0:
        scale = target_height / h
        new_w = max(1, int(w * scale))
        processed = cv2.resize(crop, (new_w, target_height), interpolation=cv2.INTER_LINEAR)
    else:
        processed = crop

    # --- Greyscale ---
    if len(processed.shape) == 3:
        grey = cv2.cvtColor(processed, cv2.COLOR_BGR2GRAY)
    else:
        grey = processed

    # Skip CLAHE and Bilateral filter as they hallucinate text on car grilles
    
    # --- Otsu binarisation ---
    if use_otsu:
        _, binary = cv2.threshold(grey, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return binary

    return grey


def get_bbox_dimensions(bbox: dict) -> Tuple[int, int]:
    """Return (width, height) of a bounding box dict."""
    return (
        int(bbox["x2"]) - int(bbox["x1"]),
        int(bbox["y2"]) - int(bbox["y1"])
    )
