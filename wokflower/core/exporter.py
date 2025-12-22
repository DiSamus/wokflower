"""Export module for saving processed images."""
import os
from typing import Optional
import svgwrite
import cv2
import numpy as np


class Exporter:
    """Export images and vector data to various formats.

    Supports SVG (vector) and PNG (raster) output.
    """

    def __init__(self, svg_precision: int = 2, png_dpi: int = 300):
        """Initialize Exporter.

        Args:
            svg_precision: Number of decimal places for SVG coordinates.
            png_dpi: DPI for PNG export.
        """
        self.svg_precision = svg_precision
        self.png_dpi = png_dpi

    def save_svg(
        self,
        svg_data: str,
        output_path: str,
        width: Optional[int] = None,
        height: Optional[int] = None,
    ) -> None:
        """Save SVG data to file.

        Args:
            svg_data: SVG content as string.
            output_path: Path to save the SVG file.
            width: Optional width override.
            height: Optional height override.
        """
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

        with open(output_path, "w") as f:
            f.write(svg_data)

    def save_png(
        self,
        image: np.ndarray,
        output_path: str,
        width: Optional[int] = None,
        height: Optional[int] = None,
    ) -> None:
        """Save image as PNG.

        Args:
            image: Image data as numpy array.
            output_path: Path to save the PNG file.
            width: Optional width for resizing.
            height: Optional height for resizing.
        """
        # Ensure output directory exists
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

        # Resize if dimensions provided
        if width or height:
            h, w = image.shape[:2]
            if width and height:
                new_size = (width, height)
            elif width:
                new_size = (width, int(h * width / w))
            else:  # height only
                new_size = (int(w * height / h), height)  # type: ignore

            image = cv2.resize(image, new_size, cv2.INTER_AREA)

        # Save
        cv2.imwrite(output_path, image)

    def create_svg_from_contours(
        self,
        contours: list,
        width: int,
        height: int,
        fill_color: str = "black",
        stroke_color: str = "none",
    ) -> str:
        """Create SVG from contours.

        Args:
            contours: List of contours.
            width: SVG width.
            height: SVG height.
            fill_color: Fill color for paths.
            stroke_color: Stroke color for paths.

        Returns:
            SVG content as string.
        """
        dwg = svgwrite.Drawing(size=(width, height))

        for contour in contours:
            # Convert contour to path
            points = contour.reshape(-1, 2)
            if len(points) < 3:
                continue

            # Create path
            path_data = f"M {points[0][0]},{points[0][1]}"
            for point in points[1:]:
                path_data += f" L {point[0]},{point[1]}"
            path_data += " Z"

            # Add to drawing
            dwg.add(dwg.path(d=path_data, fill=fill_color, stroke=stroke_color))

        return dwg.tostring()
