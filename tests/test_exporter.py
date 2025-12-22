"""Tests for Exporter module."""
import os
import tempfile
import pytest
import numpy as np
from wokflower.core.exporter import Exporter


class TestExporter:
    """Test Exporter class."""

    def test_init_default(self) -> None:
        """Test initialization with default parameters."""
        exporter = Exporter()
        assert exporter.svg_precision == 2
        assert exporter.png_dpi == 300

    def test_init_custom(self) -> None:
        """Test initialization with custom parameters."""
        exporter = Exporter(svg_precision=3, png_dpi=150)
        assert exporter.svg_precision == 3
        assert exporter.png_dpi == 150

    def test_save_svg(self) -> None:
        """Test saving SVG file."""
        exporter = Exporter()

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.svg")
            svg_data = '<svg xmlns="http://www.w3.org/2000/svg"></svg>'

            exporter.save_svg(svg_data, output_path)

            # Check file was created
            assert os.path.exists(output_path)

            # Check content
            with open(output_path, "r") as f:
                content = f.read()
                assert "<svg" in content

    def test_save_png(self) -> None:
        """Test saving PNG file."""
        exporter = Exporter()

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = os.path.join(tmpdir, "test.png")

            # Create simple image
            image = np.zeros((100, 100, 3), dtype=np.uint8)
            image[25:75, 25:75] = [255, 255, 255]

            exporter.save_png(image, output_path)

            # Check file was created
            assert os.path.exists(output_path)

    def test_create_svg_from_contours(self) -> None:
        """Test creating SVG from contours."""
        exporter = Exporter()

        # Create simple square contour
        contour = np.array([[[10, 10]], [[90, 10]], [[90, 90]], [[10, 90]]])
        contours = [contour]

        svg_data = exporter.create_svg_from_contours(
            contours, width=100, height=100
        )

        assert isinstance(svg_data, str)
        assert "<svg" in svg_data
        assert "path" in svg_data
