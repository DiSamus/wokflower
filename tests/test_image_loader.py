"""Tests for ImageLoader module."""
import os
import pytest
import numpy as np
import cv2
from wokflower.core.image_loader import ImageLoader


class TestImageLoader:
    """Test ImageLoader class."""

    def test_init_default(self) -> None:
        """Test initialization with default parameters."""
        loader = ImageLoader()
        assert loader.max_size is None

    def test_init_with_max_size(self) -> None:
        """Test initialization with max_size."""
        loader = ImageLoader(max_size=1000)
        assert loader.max_size == 1000

    def test_supported_formats(self) -> None:
        """Test supported formats list."""
        assert ".png" in ImageLoader.SUPPORTED_FORMATS
        assert ".jpg" in ImageLoader.SUPPORTED_FORMATS
        assert ".jpeg" in ImageLoader.SUPPORTED_FORMATS

    def test_load_nonexistent_file(self) -> None:
        """Test loading a file that doesn't exist."""
        loader = ImageLoader()
        with pytest.raises(FileNotFoundError):
            loader.load("nonexistent_file.png")

    def test_validate_image_none(self) -> None:
        """Test validating None image."""
        loader = ImageLoader()
        with pytest.raises(ValueError):
            loader.validate_image(None)  # type: ignore

    def test_validate_image_empty(self) -> None:
        """Test validating empty image."""
        loader = ImageLoader()
        empty_image = np.array([])
        with pytest.raises(ValueError):
            loader.validate_image(empty_image)

    def test_validate_image_valid(self) -> None:
        """Test validating valid image."""
        loader = ImageLoader()
        valid_image = np.zeros((100, 100, 3), dtype=np.uint8)
        assert loader.validate_image(valid_image) is True
