"""Wokflower - Image processing tool for creating decals and stickers.

This package provides tools for:
- Automatic contour detection
- Raster to vector conversion
- Layer separation
- Export to SVG/PNG formats
"""

__version__ = "0.1.0"
__author__ = "Wokflower Contributors"

from wokflower.core.image_loader import ImageLoader
from wokflower.core.contour_detector import ContourDetector
from wokflower.core.vectorizer import Vectorizer
from wokflower.core.layer_separator import LayerSeparator
from wokflower.core.exporter import Exporter

__all__ = [
    "ImageLoader",
    "ContourDetector",
    "Vectorizer",
    "LayerSeparator",
    "Exporter",
]
