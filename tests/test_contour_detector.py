"""Tests for ContourDetector module."""
import pytest
import numpy as np
import cv2
from wokflower.core.contour_detector import ContourDetector


class TestContourDetector:
    """Test ContourDetector class."""

    def test_init_default(self) -> None:
        """Test initialization with default parameters."""
        detector = ContourDetector()
        assert detector.threshold == 127
        assert detector.min_area == 100
        assert detector.max_area == 100000

    def test_init_custom(self) -> None:
        """Test initialization with custom parameters."""
        detector = ContourDetector(
            threshold=150, min_area=50, max_area=50000
        )
        assert detector.threshold == 150
        assert detector.min_area == 50
        assert detector.max_area == 50000

    def test_detect_empty_image(self) -> None:
        """Test detecting contours in empty (black) image."""
        detector = ContourDetector()
        image = np.zeros((100, 100), dtype=np.uint8)
        contours = detector.detect(image)
        assert isinstance(contours, list)

    def test_detect_simple_shape(self) -> None:
        """Test detecting contours in simple shape."""
        detector = ContourDetector(min_area=50)

        # Create image with white square
        image = np.zeros((200, 200), dtype=np.uint8)
        cv2.rectangle(image, (50, 50), (150, 150), 255, -1)

        contours = detector.detect(image)
        assert len(contours) > 0

    def test_get_bounding_boxes(self) -> None:
        """Test getting bounding boxes for contours."""
        detector = ContourDetector()

        # Create a simple contour
        image = np.zeros((200, 200), dtype=np.uint8)
        cv2.rectangle(image, (50, 50), (150, 150), 255, -1)

        contours = detector.detect(image)
        boxes = detector.get_bounding_boxes(contours)

        assert len(boxes) == len(contours)
        assert all(len(box) == 4 for box in boxes)
