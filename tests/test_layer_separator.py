"""Tests for LayerSeparator module."""
import pytest
import numpy as np
from wokflower.core.layer_separator import LayerSeparator, ColorLayer


class TestLayerSeparator:
    """Test LayerSeparator class."""

    def test_init_default(self) -> None:
        """Test initialization with default parameters."""
        separator = LayerSeparator()
        assert separator.num_colors == 3
        assert separator.color_tolerance == 30

    def test_init_custom(self) -> None:
        """Test initialization with custom parameters."""
        separator = LayerSeparator(num_colors=5, color_tolerance=50)
        assert separator.num_colors == 5
        assert separator.color_tolerance == 50

    def test_get_dominant_colors(self) -> None:
        """Test extracting dominant colors."""
        separator = LayerSeparator(num_colors=2)

        # Create image with two distinct colors
        image = np.zeros((100, 100, 3), dtype=np.uint8)
        image[:50, :] = [255, 0, 0]  # Red
        image[50:, :] = [0, 0, 255]  # Blue

        colors = separator.get_dominant_colors(image)
        assert len(colors) == 2
        assert all(isinstance(c, tuple) for c in colors)
        assert all(len(c) == 3 for c in colors)

    def test_color_to_name(self) -> None:
        """Test color to name conversion."""
        separator = LayerSeparator()

        # Test some basic colors
        assert "red" in separator._color_to_name((0, 0, 255))
        assert "blue" in separator._color_to_name((255, 0, 0))
        assert "green" in separator._color_to_name((0, 255, 0))
        assert "white" in separator._color_to_name((255, 255, 255))
        assert "black" in separator._color_to_name((0, 0, 0))

    def test_create_color_mask(self) -> None:
        """Test creating color mask."""
        separator = LayerSeparator(color_tolerance=10)

        # Create solid color image
        image = np.full((100, 100, 3), [128, 128, 128], dtype=np.uint8)
        mask = separator._create_color_mask(image, (128, 128, 128))

        # All pixels should match
        assert np.all(mask == 255)

    def test_merge_similar_layers(self) -> None:
        """Test merging similar color layers."""
        separator = LayerSeparator()

        # Create two similar layers
        mask1 = np.zeros((100, 100), dtype=np.uint8)
        mask1[:50, :] = 255

        mask2 = np.zeros((100, 100), dtype=np.uint8)
        mask2[50:, :] = 255

        layer1 = ColorLayer(
            color=(100, 100, 100),
            mask=mask1,
            layer=np.zeros((100, 100, 3), dtype=np.uint8),
            pixel_count=5000,
        )

        layer2 = ColorLayer(
            color=(105, 105, 105),  # Similar color
            mask=mask2,
            layer=np.zeros((100, 100, 3), dtype=np.uint8),
            pixel_count=5000,
        )

        merged = separator.merge_similar_layers([layer1, layer2], color_threshold=10.0)

        # Should merge into one layer
        assert len(merged) == 1


class TestColorLayer:
    """Test ColorLayer dataclass."""

    def test_create_color_layer(self) -> None:
        """Test creating ColorLayer instance."""
        mask = np.zeros((100, 100), dtype=np.uint8)
        layer_img = np.zeros((100, 100, 3), dtype=np.uint8)

        layer = ColorLayer(
            color=(255, 0, 0),
            mask=mask,
            layer=layer_img,
            pixel_count=1000,
        )

        assert layer.color == (255, 0, 0)
        assert layer.pixel_count == 1000
        assert layer.mask.shape == (100, 100)
        assert layer.layer.shape == (100, 100, 3)
