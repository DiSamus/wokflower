"""Wokflower - Image processing tool for creating decals and stickers.

This package provides tools for:
- Automatic contour detection
- Raster to vector conversion
- Layer separation
- Region detection and extraction
- Logo bank and matching
- Export to SVG/PNG formats
"""

__version__ = "0.1.0"
__author__ = "Wokflower Contributors"

from wokflower.core.image_loader import ImageLoader
from wokflower.core.contour_detector import ContourDetector
from wokflower.core.vectorizer import Vectorizer
from wokflower.core.layer_separator import LayerSeparator
from wokflower.core.exporter import Exporter

# Region detection modules
from wokflower.regions.region_detector import RegionDetector, Region, RegionType
from wokflower.regions.bbox_manager import BoundingBoxManager, BoundingBox
from wokflower.regions.region_classifier import RegionClassifier
from wokflower.regions.region_selector import RegionSelector

# Logo bank modules
from wokflower.logo.logo_bank import LogoBank, LogoEntry
from wokflower.logo.logo_matcher import LogoMatcher, MatchResult
from wokflower.logo.logo_replacer import LogoReplacer

__all__ = [
    # Core modules
    "ImageLoader",
    "ContourDetector",
    "Vectorizer",
    "LayerSeparator",
    "Exporter",
    # Region modules
    "RegionDetector",
    "Region",
    "RegionType",
    "BoundingBoxManager",
    "BoundingBox",
    "RegionClassifier",
    "RegionSelector",
    # Logo modules
    "LogoBank",
    "LogoEntry",
    "LogoMatcher",
    "MatchResult",
    "LogoReplacer",
]
