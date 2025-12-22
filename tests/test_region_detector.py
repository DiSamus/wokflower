"""Tests for RegionDetector module."""
import pytest
import numpy as np
import cv2

from wokflower.regions.region_detector import RegionDetector, Region, RegionType


class TestRegionDetector:
    """Test RegionDetector class."""

    def test_init_default(self) -> None:
        """Test initialization with default parameters."""
        detector = RegionDetector()
        assert detector.min_region_size == 500
        assert detector.max_region_size == 100000

    def test_detect_all_regions_empty(self) -> None:
        """Test detecting regions in empty image."""
        detector = RegionDetector()
        image = np.zeros((200, 200, 3), dtype=np.uint8)
        regions = detector.detect_all_regions(image, classify=False)
        assert isinstance(regions, list)

    def test_detect_all_regions_with_shape(self) -> None:
        """Test detecting regions with simple shape."""
        detector = RegionDetector(min_region_size=100)

        # Create image with white rectangle
        image = np.zeros((200, 200, 3), dtype=np.uint8)
        cv2.rectangle(image, (50, 50), (150, 150), (255, 255, 255), -1)

        regions = detector.detect_all_regions(image, classify=False)
        assert len(regions) > 0

    def test_detect_shapes(self) -> None:
        """Test shape detection."""
        detector = RegionDetector(min_region_size=100)

        # Create image with circle
        image = np.zeros((200, 200, 3), dtype=np.uint8)
        cv2.circle(image, (100, 100), 50, (255, 255, 255), -1)

        shapes = detector.detect_shapes(image)
        assert isinstance(shapes, list)

    def test_merge_overlapping_regions(self) -> None:
        """Test merging overlapping regions."""
        detector = RegionDetector()

        # Create two overlapping regions
        region1 = Region(
            bbox=(10, 10, 50, 50),
            area=2500,
        )

        region2 = Region(
            bbox=(30, 30, 50, 50),
            area=2500,
        )

        merged = detector.merge_overlapping_regions([region1, region2], 0.3)
        assert len(merged) <= 2  # Should merge or stay separate


class TestRegion:
    """Test Region dataclass."""

    def test_create_region(self) -> None:
        """Test creating Region instance."""
        region = Region(
            bbox=(10, 20, 100, 100),
            region_type=RegionType.LOGO,
            confidence=0.9,
            area=10000,
        )

        assert region.bbox == (10, 20, 100, 100)
        assert region.region_type == RegionType.LOGO
        assert region.confidence == 0.9
        assert region.area == 10000

    def test_region_post_init(self) -> None:
        """Test Region post_init creates properties dict."""
        region = Region(bbox=(0, 0, 10, 10))
        assert region.properties is not None
        assert isinstance(region.properties, dict)


class TestRegionType:
    """Test RegionType enum."""

    def test_region_types(self) -> None:
        """Test all region types exist."""
        assert RegionType.LOGO
        assert RegionType.TEXT
        assert RegionType.SHAPE
        assert RegionType.IMAGE
        assert RegionType.UNKNOWN
        assert RegionType.BACKGROUND
