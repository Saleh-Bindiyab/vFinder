"""
ANPR Unit Tests — Milestone 8
==============================
Tests for crop utilities, text processor, datatypes, and ANPREngine.
EasyOCR is mocked throughout — no model download required.
"""

from datetime import datetime
from typing import Optional
from unittest.mock import MagicMock, patch

import numpy as np
import pytest

# ──────────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────────

def _make_frame(h: int = 480, w: int = 640) -> np.ndarray:
    """Create a random BGR test frame."""
    return np.random.randint(0, 255, (h, w, 3), dtype=np.uint8)


def _bbox(x1=100, y1=150, x2=300, y2=350) -> dict:
    return {"x1": x1, "y1": y1, "x2": x2, "y2": y2}


# ──────────────────────────────────────────────────────────────────
# TestCrop
# ──────────────────────────────────────────────────────────────────

class TestCrop:
    """Tests for vision.anpr.crop utilities."""

    def test_extract_crop_basic(self):
        """Extract a valid sub-image from a full frame."""
        from vision.anpr.crop import extract_vehicle_crop
        frame = _make_frame()
        crop = extract_vehicle_crop(frame, _bbox(), padding_pct=0.0)
        assert crop is not None
        assert crop.shape[0] == 200   # y2 - y1
        assert crop.shape[1] == 200   # x2 - x1
        assert crop.shape[2] == 3     # BGR channels

    def test_extract_crop_with_padding(self):
        """Padding expands the crop without exceeding frame bounds."""
        from vision.anpr.crop import extract_vehicle_crop
        frame = _make_frame(480, 640)
        # bbox near edge — clamping must apply
        crop = extract_vehicle_crop(frame, _bbox(0, 0, 50, 50), padding_pct=0.5)
        assert crop is not None
        # Should not raise even at image border
        assert crop.shape[0] > 0 and crop.shape[1] > 0

    def test_extract_crop_degenerate_bbox_returns_none(self):
        """Degenerate (zero-size) bbox returns None."""
        from vision.anpr.crop import extract_vehicle_crop
        frame = _make_frame()
        crop = extract_vehicle_crop(frame, {"x1": 100, "y1": 100, "x2": 100, "y2": 100})
        assert crop is None

    def test_preprocess_crop_returns_2d_array(self):
        """Preprocessed crop should be greyscale (2D array)."""
        from vision.anpr.crop import extract_vehicle_crop, preprocess_crop_for_ocr
        frame = _make_frame()
        crop = extract_vehicle_crop(frame, _bbox())
        result = preprocess_crop_for_ocr(crop)
        assert result is not None
        assert len(result.shape) == 2    # greyscale / binary
        assert result.dtype == np.uint8

    def test_preprocess_crop_target_height(self):
        """Output crop height should match target_height."""
        from vision.anpr.crop import extract_vehicle_crop, preprocess_crop_for_ocr
        frame = _make_frame()
        crop = extract_vehicle_crop(frame, _bbox())
        result = preprocess_crop_for_ocr(crop, target_height=64)
        assert result.shape[0] == 64

    def test_preprocess_none_crop_returns_placeholder(self):
        """None/empty crop input returns a safe placeholder array."""
        from vision.anpr.crop import preprocess_crop_for_ocr
        result = preprocess_crop_for_ocr(None, target_height=128)
        assert result is not None
        assert result.shape[0] == 128

    def test_get_bbox_dimensions(self):
        """Bounding-box dimension helper returns correct (w, h)."""
        from vision.anpr.crop import get_bbox_dimensions
        w, h = get_bbox_dimensions({"x1": 10, "y1": 20, "x2": 110, "y2": 170})
        assert w == 100
        assert h == 150


# ──────────────────────────────────────────────────────────────────
# TestTextProcessor
# ──────────────────────────────────────────────────────────────────

class TestTextProcessor:
    """Tests for vision.anpr.text_processor."""

    def test_clean_plate_uppercases_and_strips(self):
        from vision.anpr.text_processor import clean_plate
        assert clean_plate("  mh12ab1234  ") == "MH12AB1234"

    def test_clean_plate_removes_special_chars(self):
        from vision.anpr.text_processor import clean_plate
        assert clean_plate("MH-12 AB 1234!") == "MH12AB1234"

    def test_clean_plate_empty_input(self):
        from vision.anpr.text_processor import clean_plate
        assert clean_plate("") == ""
        assert clean_plate("   ") == ""

    def test_validate_indian_plate_standard(self):
        from vision.anpr.text_processor import validate_indian_plate
        assert validate_indian_plate("MH12AB1234") is True
        assert validate_indian_plate("DL01XY9999") is True
        assert validate_indian_plate("KA05ZZ0001") is True

    def test_validate_indian_plate_bh_series(self):
        from vision.anpr.text_processor import validate_indian_plate
        assert validate_indian_plate("22BH1234AB") is True

    def test_validate_indian_plate_old_format(self):
        from vision.anpr.text_processor import validate_indian_plate
        assert validate_indian_plate("AP1234") is True

    def test_validate_indian_plate_rejects_garbage(self):
        from vision.anpr.text_processor import validate_indian_plate
        assert validate_indian_plate("HELLO") is False
        assert validate_indian_plate("12345678") is False
        assert validate_indian_plate("") is False
        assert validate_indian_plate("XY") is False

    def test_validate_generic_plate(self):
        from vision.anpr.text_processor import validate_generic_plate
        assert validate_generic_plate("ABC123") is True
        assert validate_generic_plate("ABCD") is True
        assert validate_generic_plate("AB") is False       # too short
        assert validate_generic_plate("ABCDEFGHIJK") is False  # too long (11)

    def test_score_confidence_indian_plate_bonus(self):
        """Valid Indian plate should get a confidence boost."""
        from vision.anpr.text_processor import score_confidence
        score_generic = score_confidence(0.70, "ABC1234")    # generic
        score_indian = score_confidence(0.70, "MH12AB1234")  # Indian standard
        assert score_indian > score_generic

    def test_score_confidence_short_plate_penalty(self):
        """Short text gets a negative confidence adjustment."""
        from vision.anpr.text_processor import score_confidence
        score_short = score_confidence(0.80, "AB")
        score_normal = score_confidence(0.80, "MH12AB1234")
        assert score_short < score_normal

    def test_score_confidence_clamps_to_0_1(self):
        """Score must always be within [0.0, 1.0]."""
        from vision.anpr.text_processor import score_confidence
        assert score_confidence(1.0, "MH12AB1234") <= 1.0
        assert score_confidence(0.0, "XY") >= 0.0

    def test_process_raw_text_full_pipeline(self):
        """Full pipeline returns (plate, confidence, valid) triple."""
        from vision.anpr.text_processor import process_raw_text
        plate, conf, valid = process_raw_text("mh-12 ab 1234", 0.80)
        assert plate == "MH12AB1234"
        assert valid is True
        assert 0.0 <= conf <= 1.0

    def test_process_raw_text_garbage_input(self):
        """Very short / non-plate text should produce is_valid=False."""
        from vision.anpr.text_processor import process_raw_text
        # "XY" is 2 chars — fails both Indian and generic validators (min 3)
        _, conf, valid = process_raw_text("XY", 0.30)
        assert valid is False
        # Pure digit string fails Indian plate pattern
        _, conf2, valid2 = process_raw_text("12345678901", 0.30)  # 11 chars — too long for generic
        assert valid2 is False

    def test_apply_ocr_substitutions(self):
        """Common OCR letter→digit substitutions applied in digit positions."""
        from vision.anpr.text_processor import apply_ocr_substitutions
        # Position 2 & 3 should be digit corrected: O→0, I→1
        result = apply_ocr_substitutions("MHIO AB1234")
        # Only positions 2-3 of "MHIO" get corrected (I and O are at positions 2,3)
        assert "1" in result or "0" in result  # at least one substitution happened


# ──────────────────────────────────────────────────────────────────
# TestDatatypes
# ──────────────────────────────────────────────────────────────────

class TestDatatypes:
    """Tests for ANPRResult and PlateDetection datatypes."""

    def _make_detection(self, track_id=1, plate="MH12AB1234", conf=0.80, valid=True):
        return __import__(
            "vision.anpr.datatypes", fromlist=["PlateDetection"]
        ).PlateDetection(
            track_id=track_id,
            raw_text=plate,
            plate_number=plate,
            confidence=conf,
            bbox={"x1": 100, "y1": 100, "x2": 200, "y2": 200},
            frame_index=0,
            is_valid=valid
        )

    def test_plate_detection_repr(self):
        from vision.anpr.datatypes import PlateDetection
        d = self._make_detection()
        assert "MH12AB1234" in repr(d)
        assert "0.80" in repr(d)

    def test_anpr_result_valid_detections_filter(self):
        from vision.anpr.datatypes import ANPRResult
        result = ANPRResult(frame_index=5)
        result.detections.append(self._make_detection(track_id=1, conf=0.90, valid=True))
        result.detections.append(self._make_detection(track_id=2, conf=0.40, valid=False))
        assert len(result.valid_detections) == 1

    def test_anpr_result_best_detection(self):
        from vision.anpr.datatypes import ANPRResult
        result = ANPRResult(frame_index=5)
        result.detections.append(self._make_detection(track_id=1, conf=0.75, valid=True))
        result.detections.append(self._make_detection(track_id=2, conf=0.90, valid=True))
        best = result.best_detection
        assert best is not None
        assert best.confidence == 0.90

    def test_anpr_result_best_detection_none_when_empty(self):
        from vision.anpr.datatypes import ANPRResult
        result = ANPRResult(frame_index=0)
        assert result.best_detection is None


# ──────────────────────────────────────────────────────────────────
# TestANPREngine
# ──────────────────────────────────────────────────────────────────

class TestANPREngine:
    """Tests for ANPREngine with EasyOCR mocked."""

    def _make_engine(self, min_confidence=0.65, ocr_interval=10):
        from vision.anpr.engine import ANPREngine
        return ANPREngine(
            min_confidence=min_confidence,
            lock_confidence=0.85,
            ocr_interval=ocr_interval,
            gpu=False
        )

    def _mock_reader(self, raw_text="MH12AB1234", confidence=0.90):
        """Build a fake EasyOCR Reader that returns a single result."""
        # EasyOCR readtext returns: [ (bbox_pts, text, confidence), ... ]
        fake_bbox = [[0, 0], [100, 0], [100, 20], [0, 20]]
        mock = MagicMock()
        mock.readtext.return_value = [(fake_bbox, raw_text, confidence)]
        return mock

    def test_engine_initializes_without_loading_easyocr(self):
        """ANPREngine import must NOT trigger EasyOCR model load."""
        engine = self._make_engine()
        assert engine._reader is None

    def test_read_plate_mocked_ocr_returns_detection(self):
        """Successful OCR read produces a PlateDetection above threshold."""
        engine = self._make_engine()
        engine._reader = self._mock_reader("MH12AB1234", 0.90)

        frame = _make_frame()
        detection = engine.read_plate(frame, _bbox(), track_id=1, frame_index=0)

        assert detection is not None
        assert detection.plate_number == "MH12AB1234"
        assert detection.track_id == 1
        assert detection.confidence >= engine.min_confidence

    def test_read_plate_low_confidence_rejected(self):
        """Plate reads below min_confidence threshold are dropped."""
        engine = self._make_engine(min_confidence=0.90)
        # Return a low OCR confidence so combined score stays below 0.90
        engine._reader = self._mock_reader("ABCD1234", 0.30)

        frame = _make_frame()
        detection = engine.read_plate(frame, _bbox(), track_id=1, frame_index=0)
        assert detection is None

    def test_rate_limiting_skips_ocr_between_intervals(self):
        """OCR should only run every ocr_interval frames; other frames are skipped."""
        engine = self._make_engine(ocr_interval=10)
        # Use conf=0.68 with a generic (non-Indian) plate so the combined score
        # stays below lock_confidence=0.85: 0.68 + 0.05 (generic bonus) = 0.73 < 0.85
        # This means the track is NOT locked after the first read, so OCR fires again at frame 10.
        engine._reader = self._mock_reader("ABC1234", 0.68)

        frame = _make_frame()

        # Frame 0 — OCR runs
        det0 = engine.read_plate(frame, _bbox(), track_id=1, frame_index=0)
        assert det0 is not None

        call_count_after_first = engine._reader.readtext.call_count

        # Frames 1–9 — OCR should NOT run again (interval not reached)
        for fi in range(1, 10):
            engine.read_plate(frame, _bbox(), track_id=1, frame_index=fi)

        # readtext call count must not have increased during frames 1-9
        assert engine._reader.readtext.call_count == call_count_after_first

        # Frame 10 — interval reached, OCR runs again
        engine.read_plate(frame, _bbox(), track_id=1, frame_index=10)
        assert engine._reader.readtext.call_count == call_count_after_first + 1


    def test_high_confidence_lock_prevents_further_ocr(self):
        """After a plate is locked (≥ lock_confidence) no more OCR calls are made."""
        engine = self._make_engine(ocr_interval=1)
        engine._reader = self._mock_reader("MH12AB1234", 0.90)
        engine.lock_confidence = 0.85

        frame = _make_frame()

        # Frame 0 — OCR runs, plate locked
        engine.read_plate(frame, _bbox(), track_id=5, frame_index=0)
        calls_after_lock = engine._reader.readtext.call_count

        # Subsequent frames should not trigger further OCR
        for fi in range(1, 5):
            engine.read_plate(frame, _bbox(), track_id=5, frame_index=fi)

        assert engine._reader.readtext.call_count == calls_after_lock

    def test_reset_track_clears_state(self):
        """reset_track clears confirmed plate and OCR frame counter."""
        engine = self._make_engine()
        engine._reader = self._mock_reader("MH12AB1234", 0.90)

        frame = _make_frame()
        engine.read_plate(frame, _bbox(), track_id=1, frame_index=0)

        assert engine.get_confirmed_plate(1) is not None
        engine.reset_track(1)
        assert engine.get_confirmed_plate(1) is None

    def test_reset_clears_all_state(self):
        """reset() purges all tracks from the engine."""
        engine = self._make_engine()
        engine._reader = self._mock_reader("MH12AB1234", 0.90)

        frame = _make_frame()
        engine.read_plate(frame, _bbox(), track_id=1, frame_index=0)
        engine.read_plate(frame, _bbox(), track_id=2, frame_index=0)

        engine.reset()
        assert engine.get_confirmed_plate(1) is None
        assert engine.get_confirmed_plate(2) is None
        assert len(engine._track_last_ocr_frame) == 0

    def test_ocr_error_handled_gracefully(self):
        """If EasyOCR raises an exception, read_plate returns None without crashing."""
        engine = self._make_engine()
        mock_reader = MagicMock()
        mock_reader.readtext.side_effect = RuntimeError("CUDA OOM")
        engine._reader = mock_reader

        frame = _make_frame()
        result = engine.read_plate(frame, _bbox(), track_id=1, frame_index=0)
        assert result is None

    def test_degenerate_bbox_returns_none(self):
        """Zero-size bbox (degenerate box) should not crash and returns None."""
        engine = self._make_engine()
        engine._reader = self._mock_reader()

        frame = _make_frame()
        result = engine.read_plate(
            frame,
            {"x1": 50, "y1": 50, "x2": 50, "y2": 50},  # zero area
            track_id=1,
            frame_index=0
        )
        assert result is None
