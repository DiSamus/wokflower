"""Tests for Vectorizer module."""
import pytest
import numpy as np
from wokflower.core.vectorizer import Vectorizer


class TestVectorizer:
    """Test Vectorizer class."""

    def test_init_default(self) -> None:
        """Test initialization with default parameters."""
        vectorizer = Vectorizer()
        assert vectorizer.turdsize == 2
        assert vectorizer.turnpolicy == "minority"
        assert vectorizer.opticurve is True

    def test_init_custom(self) -> None:
        """Test initialization with custom parameters."""
        vectorizer = Vectorizer(
            turdsize=5,
            turnpolicy="majority",
            opticurve=False,
        )
        assert vectorizer.turdsize == 5
        assert vectorizer.turnpolicy == "majority"
        assert vectorizer.opticurve is False

    def test_is_potrace_available(self) -> None:
        """Test checking potrace availability."""
        available = Vectorizer.is_potrace_available()
        assert isinstance(available, bool)

    def test_vectorize_binary_image(self) -> None:
        """Test vectorizing a binary image."""
        vectorizer = Vectorizer()

        # Create simple binary image
        image = np.zeros((100, 100), dtype=np.uint8)
        image[25:75, 25:75] = 255

        svg_data = vectorizer.vectorize(image, use_potrace=False)
        assert isinstance(svg_data, str)
        assert "<svg" in svg_data
        assert "</svg>" in svg_data

    def test_vectorize_contours_empty(self) -> None:
        """Test vectorizing empty contours list."""
        vectorizer = Vectorizer()
        svg_data = vectorizer.vectorize_contours([])
        assert isinstance(svg_data, str)
        assert "<svg" in svg_data

    def test_prepare_binary_image_grayscale(self) -> None:
        """Test preparing grayscale image."""
        vectorizer = Vectorizer()

        # Create grayscale image with multiple values
        image = np.random.randint(0, 256, (100, 100), dtype=np.uint8)
        binary = vectorizer._prepare_binary_image(image)

        # Should be binary (only 0 and 255)
        unique_values = np.unique(binary)
        assert len(unique_values) <= 2
        assert all(v in [0, 255] for v in unique_values)

    def test_prepare_binary_image_color(self) -> None:
        """Test preparing color image."""
        vectorizer = Vectorizer()

        # Create color image
        image = np.random.randint(0, 256, (100, 100, 3), dtype=np.uint8)
        binary = vectorizer._prepare_binary_image(image)

        # Should be grayscale binary
        assert len(binary.shape) == 2
        unique_values = np.unique(binary)
        assert len(unique_values) <= 2
