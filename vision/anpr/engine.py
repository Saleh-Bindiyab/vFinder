"""
ANPR Engine — Milestone 8
===========================
Main orchestrator for the Automatic Number Plate Recognition pipeline.

Processing flow for each tracked vehicle:
  Frame → extract_vehicle_crop → preprocess_crop_for_ocr
       → EasyOCR.readtext → process_raw_text → PlateDetection

Design decisions:
  - Lazy EasyOCR initialisation: the Reader is created on the first OCR call,
    not at import time, to avoid a 1–2 s model-load delay when the module
    is imported but ANPR is not immediately used.
  - Per-track rate limiting: OCR runs only every ``ocr_interval`` frames for
    each track. Between OCR runs the last confirmed plate (if any) is reused.
  - Confidence gating: reads below ``min_confidence`` are silently discarded.
  - High-confidence locking: once a track reaches ``lock_confidence`` the plate
    is accepted as definitive and no further OCR runs are scheduled for it.
"""

import logging
from datetime import datetime
from typing import Dict, List, Optional

import numpy as np

from vision.anpr.crop import extract_vehicle_crop, preprocess_crop_for_ocr
from vision.anpr.datatypes import ANPRResult, PlateDetection
from vision.anpr.text_processor import process_raw_text

logger = logging.getLogger(__name__)


class ANPREngine:
    """
    Automatic Number Plate Recognition engine wrapping EasyOCR.

    Args:
        min_confidence:  Minimum combined confidence to accept a plate read.
        lock_confidence: Once a track achieves this confidence, it is locked
                         and no further OCR is performed.
        ocr_interval:    Number of frames between OCR attempts per track.
        gpu:             Pass ``True`` to enable CUDA acceleration in EasyOCR.
        languages:       Language codes for EasyOCR (default English only).
    """

    def __init__(
        self,
        min_confidence: float = 0.65,
        lock_confidence: float = 0.85,
        ocr_interval: int = 10,
        gpu: bool = False,
        languages: Optional[List[str]] = None
    ) -> None:
        self.min_confidence = min_confidence
        self.lock_confidence = lock_confidence
        self.ocr_interval = ocr_interval
        self.gpu = gpu
        self.languages = languages or ["en"]

        # Lazy-loaded EasyOCR reader (None until first use)
        self._reader = None

        # Per-track state: last frame OCR was run
        self._track_last_ocr_frame: Dict[int, int] = {}

        # Per-track confirmed plates (track_id → PlateDetection)
        self._confirmed_plates: Dict[int, PlateDetection] = {}

    # ── Internal helpers ────────────────────────────────────────────────────

    @property
    def reader(self):
        """Lazily initialise EasyOCR Reader on first use."""
        if self._reader is None:
            try:
                import easyocr  # type: ignore
                logger.info(
                    "Initializing EasyOCR Reader (languages=%s, gpu=%s). "
                    "Model weights will be downloaded on first use (~120 MB).",
                    self.languages,
                    self.gpu
                )
                self._reader = easyocr.Reader(self.languages, gpu=self.gpu, verbose=False)
                logger.info("EasyOCR Reader initialized.")
            except ImportError as exc:
                raise RuntimeError(
                    "EasyOCR is not installed. Run: pip install easyocr"
                ) from exc
        return self._reader

    def _should_run_ocr(self, track_id: int, frame_index: int) -> bool:
        """Return True if this track is due for an OCR run on this frame."""
        # Already locked with high-confidence plate
        if track_id in self._confirmed_plates:
            if self._confirmed_plates[track_id].confidence >= self.lock_confidence:
                return False

        last = self._track_last_ocr_frame.get(track_id, -self.ocr_interval)
        return (frame_index - last) >= self.ocr_interval

    def _run_easyocr(self, preprocessed: np.ndarray) -> List[tuple]:
        """
        Run EasyOCR on a preprocessed crop image.

        Returns:
            List of (bbox_points, text, confidence) tuples from EasyOCR.
        """
        return self.reader.readtext(
            preprocessed,
            allowlist="ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789",
            detail=1,
            paragraph=False,
            min_size=10,
            text_threshold=0.3,
            mag_ratio=2.0
        )

    def _pick_best_result(self, ocr_results: list) -> Optional[tuple]:
        """
        Select the highest-confidence OCR result from readtext output
        after applying our custom text processing scoring.
        Handles 2-line license plates by testing vertically adjacent combinations.
        """
        if not ocr_results:
            return None
            
        best_score = -1.0
        best_result = None
        
        from vision.anpr.text_processor import process_raw_text
        
        # Test individual strings
        for r in ocr_results:
            raw_text, ocr_conf = r[1], r[2]
            _, final_conf, _ = process_raw_text(raw_text, ocr_conf)
            if final_conf > best_score:
                best_score = final_conf
                best_result = (raw_text, ocr_conf)
                
        # Test 2-line combinations (sort by Y coordinate)
        if len(ocr_results) > 1:
            sorted_results = sorted(ocr_results, key=lambda r: r[0][0][1])
            for i in range(len(sorted_results) - 1):
                text1, conf1 = sorted_results[i][1], sorted_results[i][2]
                text2, conf2 = sorted_results[i+1][1], sorted_results[i+1][2]
                
                combined_text = text1 + text2
                avg_conf = (conf1 + conf2) / 2.0
                
                _, final_conf, _ = process_raw_text(combined_text, avg_conf)
                if final_conf > best_score:
                    best_score = final_conf
                    best_result = (combined_text, avg_conf)
                    
        return best_result

    # ── Public API ───────────────────────────────────────────────────────────

    def read_plate(
        self,
        frame: np.ndarray,
        bbox: dict,
        track_id: int,
        frame_index: int = 0
    ) -> Optional[PlateDetection]:
        """
        Attempt to read a license plate from a single vehicle crop.

        Args:
            frame:        Full BGR video frame.
            bbox:         Vehicle bounding box {"x1", "y1", "x2", "y2"}.
            track_id:     ByteTracker track ID for this vehicle.
            frame_index:  Current frame number.

        Returns:
            ``PlateDetection`` if a valid plate was read with sufficient
            confidence, otherwise ``None``.
        """
        if not self._should_run_ocr(track_id, frame_index):
            return self._confirmed_plates.get(track_id)

        self._track_last_ocr_frame[track_id] = frame_index

        # Extract and preprocess crop
        crop = extract_vehicle_crop(frame, bbox)
        if crop is None:
            return None

        processed = preprocess_crop_for_ocr(crop)

        # Run OCR
        try:
            ocr_results = self._run_easyocr(processed)
        except Exception as exc:
            logger.warning("EasyOCR error on track %d frame %d: %s", track_id, frame_index, exc)
            return None

        best = self._pick_best_result(ocr_results)
        if best is None:
            logger.info("Track %d: EasyOCR returned no text on frame %d", track_id, frame_index)
            return None

        raw_text, ocr_conf = best
        plate_number, confidence, is_valid = process_raw_text(raw_text, ocr_conf)

        if confidence < self.min_confidence:
            logger.info(
                "Track %d plate '%s' (raw: '%s') rejected (conf=%.2f < min=%.2f, valid=%s)",
                track_id, plate_number, raw_text, confidence, self.min_confidence, is_valid
            )
            return None

        detection = PlateDetection(
            track_id=track_id,
            raw_text=raw_text,
            plate_number=plate_number,
            confidence=confidence,
            bbox=bbox,
            frame_index=frame_index,
            timestamp=datetime.utcnow(),
            is_valid=is_valid
        )

        # Update confirmed plate if new read is better
        existing = self._confirmed_plates.get(track_id)
        if existing is None or confidence > existing.confidence:
            self._confirmed_plates[track_id] = detection
            logger.info(
                "Track %d: plate '%s' (conf=%.2f, valid=%s)",
                track_id, plate_number, confidence, is_valid
            )

        return detection

    def process_detections(
        self,
        frame: np.ndarray,
        tracks: list,
        frame_index: int = 0
    ) -> ANPRResult:
        """
        Batch-process all active tracks in a single frame.

        Args:
            frame:        Full BGR video frame.
            tracks:       List of objects with ``.track_id`` and ``.bbox``
                          attributes (compatible with M4 ``Track`` dataclass).
            frame_index:  Current frame number.

        Returns:
            ``ANPRResult`` containing all plate reads for this frame.
        """
        h, w = frame.shape[:2]
        result = ANPRResult(
            frame_index=frame_index,
            frame_width=w,
            frame_height=h
        )

        for track in tracks:
            bbox = {
                "x1": int(track.bbox[0]),
                "y1": int(track.bbox[1]),
                "x2": int(track.bbox[2]),
                "y2": int(track.bbox[3]),
            }
            detection = self.read_plate(
                frame=frame,
                bbox=bbox,
                track_id=track.track_id,
                frame_index=frame_index
            )
            if detection is not None:
                result.detections.append(detection)

        return result

    def get_confirmed_plate(self, track_id: int) -> Optional[PlateDetection]:
        """Return the best confirmed plate for a given track, if any."""
        return self._confirmed_plates.get(track_id)

    def reset_track(self, track_id: int) -> None:
        """Clear all state for a track (call when a track is lost/removed)."""
        self._confirmed_plates.pop(track_id, None)
        self._track_last_ocr_frame.pop(track_id, None)

    def reset(self) -> None:
        """Reset all internal state (e.g. on camera stream restart)."""
        self._confirmed_plates.clear()
        self._track_last_ocr_frame.clear()
        logger.info("ANPREngine state reset.")
