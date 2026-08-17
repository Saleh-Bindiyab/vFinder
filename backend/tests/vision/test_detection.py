"""
vFinder — Vision Detection Tests
================================
Tests for YOLODetector and Datatypes.
"""

import os

import numpy as np
import pytest

from vision.detection import BoundingBox, Detection, YOLODetector

# Resolve model path relative to this test file: tests/vision/ -> ../../.. -> e:/vFinder/
PROJECT_ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DEFAULT_MODEL = os.path.join(PROJECT_ROOT, "models", "yolov8n.pt")

@pytest.fixture(scope="session")
def yolo_model_path():
    """Ensure the YOLO model is downloaded before running detection tests."""
    if not os.path.exists(DEFAULT_MODEL):
        import sys
        script_path = os.path.join(PROJECT_ROOT, "scripts", "download_models.py")
        os.system(f"{sys.executable} {script_path}")
        
    if not os.path.exists(DEFAULT_MODEL):
        pytest.fail(f"Failed to download YOLO model to {DEFAULT_MODEL}")
        
    return DEFAULT_MODEL


class TestDatatypes:
    
    def test_bounding_box_properties(self):
        """Test BoundingBox width, height, and center calculations."""
        bbox = BoundingBox(x1=10, y1=20, x2=110, y2=120)
        
        assert bbox.width == 100
        assert bbox.height == 100
        assert bbox.center == (60, 70)


class TestYOLODetector:
    
    def test_detector_initialization(self, yolo_model_path):
        """Test that the detector loads the model successfully."""
        detector = YOLODetector(model_path=yolo_model_path, confidence_threshold=0.25)
        assert detector.model is not None
        assert detector.confidence_threshold == 0.25

    def test_detect_no_vehicles(self, yolo_model_path):
        """Test detection on a blank image (should yield 0 detections)."""
        detector = YOLODetector(model_path=yolo_model_path, confidence_threshold=0.25)
        
        # Create a completely black image (RGB)
        blank_image = np.zeros((640, 640, 3), dtype=np.uint8)
        
        detections = detector.detect(blank_image)
        
        # Expecting empty list since there are no cars in a black square
        assert isinstance(detections, list)
        assert len(detections) == 0

    def test_detection_dataclass_structure(self, yolo_model_path):
        """Test that detect returns properly populated Detection objects."""
        # For a true positive test, we would normally use a real image of a car.
        # Here we mock the YOLO model's inference to ensure our wrapper parses results correctly.
        detector = YOLODetector(model_path=yolo_model_path, confidence_threshold=0.5)
        
        # We can simulate the output by monkeypatching the model call, but it's simpler
        # to just verify the wrapper's contract using a dummy wrapper logic if needed.
        # Let's mock the internal YOLO model call just to test the mapping logic.
        
        class MockBox:
            def __init__(self, xyxy, conf, cls):
                self.xyxy = [xyxy]
                self.conf = [conf]
                self.cls = [cls]
                
        class MockResult:
            def __init__(self, boxes):
                self.boxes = boxes
                
        class MockModel:
            def __call__(self, frame, verbose=False):
                # 2 is car, 0 is person (should be filtered out)
                return [MockResult([
                    MockBox([10, 20, 110, 120], 0.9, 2), # Car, high confidence
                    MockBox([200, 200, 250, 300], 0.9, 0), # Person, should filter
                    MockBox([300, 300, 400, 400], 0.4, 2)  # Car, low confidence, should filter
                ])]
        
        # Replace the real model with our mock
        detector.model = MockModel()
        
        dummy_frame = np.zeros((640, 640, 3), dtype=np.uint8)
        detections = detector.detect(dummy_frame)
        
        # Only the first car should make it through
        assert len(detections) == 1
        
        det = detections[0]
        assert isinstance(det, Detection)
        assert det.class_id == 2
        assert det.class_name == "car"
        assert det.confidence == 0.9
        assert det.bbox.x1 == 10
        assert det.bbox.y2 == 120
        assert det.track_id == -1 # Default value
