"""Region detection module for automatic ROI detection."""
from enum import Enum
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
import numpy as np
import cv2


class RegionType(Enum):
    """Type of detected region."""

    UNKNOWN = "unknown"
    LOGO = "logo"
    TEXT = "text"
    SHAPE = "shape"
    IMAGE = "image"
    BACKGROUND = "background"


@dataclass
class Region:
    """Represents a detected region in an image.

    Attributes:
        bbox: Bounding box as (x, y, width, height).
        region_type: Type of region (logo, text, etc.).
        confidence: Confidence score (0.0 to 1.0).
        contour: Contour points of the region.
        mask: Binary mask of the region.
        area: Area in pixels.
        properties: Additional properties (aspect ratio, etc.).
    """

    bbox: Tuple[int, int, int, int]
    region_type: RegionType = RegionType.UNKNOWN
    confidence: float = 0.0
    contour: Optional[np.ndarray] = None
    mask: Optional[np.ndarray] = None
    area: int = 0
    properties: Dict = None

    def __post_init__(self) -> None:
        """Initialize properties dict if not provided."""
        if self.properties is None:
            self.properties = {}


class RegionDetector:
    """Detect regions of interest in images automatically.

    Detects logos, text, shapes, and other elements for isolation.
    """

    def __init__(
        self,
        min_region_size: int = 500,
        max_region_size: int = 100000,
        edge_threshold1: int = 50,
        edge_threshold2: int = 150,
        padding: int = 5,
    ):
        """Initialize RegionDetector.

        Args:
            min_region_size: Minimum area for valid region (pixels).
            max_region_size: Maximum area for valid region (pixels).
            edge_threshold1: Lower threshold for Canny edge detection.
            edge_threshold2: Upper threshold for Canny edge detection.
            padding: Padding around detected regions (pixels).
        """
        self.min_region_size = min_region_size
        self.max_region_size = max_region_size
        self.edge_threshold1 = edge_threshold1
        self.edge_threshold2 = edge_threshold2
        self.padding = padding

    def detect_all_regions(
        self, image: np.ndarray, classify: bool = True
    ) -> List[Region]:
        """Detect all regions of interest in image.

        Args:
            image: Input image (BGR).
            classify: Whether to classify region types.

        Returns:
            List of detected Region objects.
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Edge detection
        edges = cv2.Canny(gray, self.edge_threshold1, self.edge_threshold2)

        # Morphological operations to connect edges
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        closed = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel, iterations=2)

        # Find contours
        contours, hierarchy = cv2.findContours(
            closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        regions = []
        for contour in contours:
            # Get bounding box
            x, y, w, h = cv2.boundingRect(contour)
            area = cv2.contourArea(contour)

            # Filter by size
            if not (self.min_region_size <= area <= self.max_region_size):
                continue

            # Add padding
            img_h, img_w = image.shape[:2]
            x = max(0, x - self.padding)
            y = max(0, y - self.padding)
            w = min(img_w - x, w + 2 * self.padding)
            h = min(img_h - y, h + 2 * self.padding)

            # Create mask
            mask = np.zeros(image.shape[:2], dtype=np.uint8)
            cv2.drawContours(mask, [contour], -1, 255, -1)

            # Calculate properties
            aspect_ratio = w / h if h > 0 else 0
            extent = area / (w * h) if (w * h) > 0 else 0

            properties = {
                "aspect_ratio": aspect_ratio,
                "extent": extent,
                "perimeter": cv2.arcLength(contour, True),
            }

            region = Region(
                bbox=(x, y, w, h),
                region_type=RegionType.UNKNOWN,
                confidence=0.0,
                contour=contour,
                mask=mask,
                area=int(area),
                properties=properties,
            )

            regions.append(region)

        # Classify regions if requested
        if classify:
            from wokflower.regions.region_classifier import RegionClassifier

            classifier = RegionClassifier()
            regions = classifier.classify_regions(image, regions)

        return regions

    def detect_logos(
        self, image: np.ndarray, min_complexity: float = 0.3
    ) -> List[Region]:
        """Detect logo-like regions.

        Logos typically have:
        - Compact shape (good extent)
        - Moderate complexity
        - Distinct colors
        - Medium size

        Args:
            image: Input image (BGR).
            min_complexity: Minimum complexity threshold.

        Returns:
            List of logo regions.
        """
        all_regions = self.detect_all_regions(image, classify=False)
        logos = []

        for region in all_regions:
            # Extract region
            x, y, w, h = region.bbox
            roi = image[y : y + h, x : x + w]

            # Calculate complexity (edges / area)
            gray_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY) if len(roi.shape) == 3 else roi
            edges = cv2.Canny(gray_roi, 50, 150)
            complexity = np.count_nonzero(edges) / (w * h)

            # Check logo criteria
            aspect_ratio = region.properties.get("aspect_ratio", 0)
            extent = region.properties.get("extent", 0)

            is_logo = (
                complexity >= min_complexity
                and 0.3 <= aspect_ratio <= 3.0  # Not too elongated
                and extent >= 0.5  # Compact shape
                and 1000 <= region.area <= 50000  # Medium size
            )

            if is_logo:
                region.region_type = RegionType.LOGO
                region.confidence = min(1.0, complexity / min_complexity)
                logos.append(region)

        return logos

    def detect_text_regions(self, image: np.ndarray) -> List[Region]:
        """Detect text-like regions.

        Text regions typically have:
        - High aspect ratio (wide/narrow)
        - Multiple small components
        - Regular spacing

        Args:
            image: Input image (BGR).

        Returns:
            List of text regions.
        """
        all_regions = self.detect_all_regions(image, classify=False)
        text_regions = []

        for region in all_regions:
            aspect_ratio = region.properties.get("aspect_ratio", 0)

            # Text is typically wide or very narrow
            is_text = (
                (aspect_ratio > 3.0 or aspect_ratio < 0.3)
                and 200 <= region.area <= 20000
            )

            if is_text:
                region.region_type = RegionType.TEXT
                region.confidence = 0.7  # Moderate confidence for heuristic
                text_regions.append(region)

        return text_regions

    def detect_shapes(
        self, image: np.ndarray, min_vertices: int = 3, max_vertices: int = 12
    ) -> List[Region]:
        """Detect geometric shapes (circles, squares, triangles, etc.).

        Args:
            image: Input image (BGR).
            min_vertices: Minimum vertices for polygons.
            max_vertices: Maximum vertices for polygons.

        Returns:
            List of shape regions.
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Threshold
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

        # Find contours
        contours, _ = cv2.findContours(
            binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )

        shapes = []

        for contour in contours:
            area = cv2.contourArea(contour)
            if area < self.min_region_size:
                continue

            # Approximate polygon
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)

            num_vertices = len(approx)

            # Check if it's a recognizable shape
            if min_vertices <= num_vertices <= max_vertices:
                x, y, w, h = cv2.boundingRect(contour)

                # Create mask
                mask = np.zeros(image.shape[:2], dtype=np.uint8)
                cv2.drawContours(mask, [contour], -1, 255, -1)

                # Identify shape type
                shape_name = self._identify_shape(num_vertices, approx, area, w, h)

                region = Region(
                    bbox=(x, y, w, h),
                    region_type=RegionType.SHAPE,
                    confidence=0.9,
                    contour=contour,
                    mask=mask,
                    area=int(area),
                    properties={
                        "shape_name": shape_name,
                        "vertices": num_vertices,
                        "aspect_ratio": w / h if h > 0 else 0,
                    },
                )

                shapes.append(region)

        return shapes

    def _identify_shape(
        self, vertices: int, approx: np.ndarray, area: float, w: int, h: int
    ) -> str:
        """Identify specific shape type.

        Args:
            vertices: Number of vertices.
            approx: Approximated polygon.
            area: Contour area.
            w: Width of bounding box.
            h: Height of bounding box.

        Returns:
            Shape name (e.g., "circle", "square", "triangle").
        """
        if vertices == 3:
            return "triangle"
        elif vertices == 4:
            aspect_ratio = w / h if h > 0 else 0
            if 0.95 <= aspect_ratio <= 1.05:
                return "square"
            else:
                return "rectangle"
        elif vertices == 5:
            return "pentagon"
        elif vertices == 6:
            return "hexagon"
        elif vertices > 10:
            # Check if it's a circle
            perimeter = cv2.arcLength(approx, True)
            circularity = 4 * np.pi * area / (perimeter * perimeter) if perimeter > 0 else 0
            if circularity > 0.8:
                return "circle"
            else:
                return "ellipse"
        else:
            return "polygon"

    def merge_overlapping_regions(
        self, regions: List[Region], overlap_threshold: float = 0.5
    ) -> List[Region]:
        """Merge overlapping regions.

        Args:
            regions: List of regions.
            overlap_threshold: Minimum overlap ratio to merge (0.0 to 1.0).

        Returns:
            List of merged regions.
        """
        if not regions:
            return []

        merged = []
        used = set()

        for i, region1 in enumerate(regions):
            if i in used:
                continue

            x1, y1, w1, h1 = region1.bbox
            merged_bbox = [x1, y1, x1 + w1, y1 + h1]  # [x1, y1, x2, y2]

            for j, region2 in enumerate(regions[i + 1 :], start=i + 1):
                if j in used:
                    continue

                x2, y2, w2, h2 = region2.bbox

                # Calculate overlap
                overlap = self._calculate_overlap(
                    (x1, y1, w1, h1), (x2, y2, w2, h2)
                )

                if overlap >= overlap_threshold:
                    # Merge bounding boxes
                    merged_bbox[0] = min(merged_bbox[0], x2)
                    merged_bbox[1] = min(merged_bbox[1], y2)
                    merged_bbox[2] = max(merged_bbox[2], x2 + w2)
                    merged_bbox[3] = max(merged_bbox[3], y2 + h2)
                    used.add(j)

            # Create merged region
            x1, y1, x2, y2 = merged_bbox
            merged_region = Region(
                bbox=(x1, y1, x2 - x1, y2 - y1),
                region_type=region1.region_type,
                confidence=region1.confidence,
                area=(x2 - x1) * (y2 - y1),
            )
            merged.append(merged_region)
            used.add(i)

        return merged

    def _calculate_overlap(
        self, bbox1: Tuple[int, int, int, int], bbox2: Tuple[int, int, int, int]
    ) -> float:
        """Calculate overlap ratio between two bounding boxes.

        Args:
            bbox1: First bbox as (x, y, w, h).
            bbox2: Second bbox as (x, y, w, h).

        Returns:
            Overlap ratio (0.0 to 1.0).
        """
        x1, y1, w1, h1 = bbox1
        x2, y2, w2, h2 = bbox2

        # Calculate intersection
        x_left = max(x1, x2)
        y_top = max(y1, y2)
        x_right = min(x1 + w1, x2 + w2)
        y_bottom = min(y1 + h1, y2 + h2)

        if x_right < x_left or y_bottom < y_top:
            return 0.0

        intersection_area = (x_right - x_left) * (y_bottom - y_top)
        bbox1_area = w1 * h1
        bbox2_area = w2 * h2

        # Calculate overlap as ratio of intersection to smaller bbox
        smaller_area = min(bbox1_area, bbox2_area)
        overlap = intersection_area / smaller_area if smaller_area > 0 else 0.0

        return overlap
