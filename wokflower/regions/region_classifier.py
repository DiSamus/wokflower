"""Region classification module."""
from typing import List, Tuple
import numpy as np
import cv2

from wokflower.regions.region_detector import Region, RegionType


class RegionClassifier:
    """Classify detected regions into types (logo, text, shape, etc.)."""

    def __init__(
        self,
        logo_min_complexity: float = 0.3,
        text_aspect_ratio_threshold: float = 3.0,
        shape_circularity_threshold: float = 0.7,
    ):
        """Initialize RegionClassifier.

        Args:
            logo_min_complexity: Minimum edge complexity for logos.
            text_aspect_ratio_threshold: Min aspect ratio for text.
            shape_circularity_threshold: Min circularity for geometric shapes.
        """
        self.logo_min_complexity = logo_min_complexity
        self.text_aspect_ratio_threshold = text_aspect_ratio_threshold
        self.shape_circularity_threshold = shape_circularity_threshold

    def classify_regions(
        self, image: np.ndarray, regions: List[Region]
    ) -> List[Region]:
        """Classify list of regions.

        Args:
            image: Original image.
            regions: List of regions to classify.

        Returns:
            List of regions with updated types and confidence.
        """
        for region in regions:
            region_type, confidence = self.classify_region(image, region)
            region.region_type = region_type
            region.confidence = confidence

        return regions

    def classify_region(
        self, image: np.ndarray, region: Region
    ) -> Tuple[RegionType, float]:
        """Classify a single region.

        Args:
            image: Original image.
            region: Region to classify.

        Returns:
            Tuple of (RegionType, confidence_score).
        """
        x, y, w, h = region.bbox

        # Extract ROI
        roi = image[y : y + h, x : x + w]

        if roi.size == 0:
            return RegionType.UNKNOWN, 0.0

        # Calculate features
        features = self._extract_features(roi, region)

        # Classification logic
        scores = {
            RegionType.LOGO: self._score_logo(features),
            RegionType.TEXT: self._score_text(features),
            RegionType.SHAPE: self._score_shape(features),
            RegionType.IMAGE: self._score_image(features),
        }

        # Get best classification
        best_type = max(scores, key=scores.get)
        confidence = scores[best_type]

        # If confidence is too low, mark as unknown
        if confidence < 0.3:
            return RegionType.UNKNOWN, confidence

        return best_type, confidence

    def _extract_features(
        self, roi: np.ndarray, region: Region
    ) -> dict:
        """Extract features from region ROI.

        Args:
            roi: Region of interest image.
            region: Region object.

        Returns:
            Dictionary of features.
        """
        # Convert to grayscale if needed
        if len(roi.shape) == 3:
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        else:
            gray = roi.copy()

        h, w = gray.shape

        # Edge complexity
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.count_nonzero(edges) / (w * h) if (w * h) > 0 else 0

        # Color complexity (if color image)
        if len(roi.shape) == 3:
            unique_colors = len(np.unique(roi.reshape(-1, 3), axis=0))
            color_complexity = unique_colors / (w * h) if (w * h) > 0 else 0
        else:
            color_complexity = 0

        # Texture (standard deviation of pixel values)
        texture = np.std(gray)

        # Aspect ratio
        aspect_ratio = region.properties.get("aspect_ratio", w / h if h > 0 else 0)

        # Extent (how much of bounding box is filled)
        extent = region.properties.get("extent", region.area / (w * h) if (w * h) > 0 else 0)

        # Circularity (if contour available)
        circularity = 0.0
        if region.contour is not None:
            perimeter = cv2.arcLength(region.contour, True)
            if perimeter > 0:
                circularity = 4 * np.pi * region.area / (perimeter * perimeter)

        # Horizontal/vertical line detection (for text)
        sobel_x = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobel_y = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        horizontal_edges = np.mean(np.abs(sobel_y))
        vertical_edges = np.mean(np.abs(sobel_x))

        return {
            "edge_density": edge_density,
            "color_complexity": color_complexity,
            "texture": texture,
            "aspect_ratio": aspect_ratio,
            "extent": extent,
            "circularity": circularity,
            "horizontal_edges": horizontal_edges,
            "vertical_edges": vertical_edges,
            "area": region.area,
            "width": w,
            "height": h,
        }

    def _score_logo(self, features: dict) -> float:
        """Score region as logo.

        Logos typically have:
        - Medium to high edge complexity
        - Multiple colors
        - Compact shape (high extent)
        - Moderate size
        - Balanced aspect ratio

        Args:
            features: Feature dictionary.

        Returns:
            Confidence score (0.0 to 1.0).
        """
        score = 0.0

        # Edge complexity (logos have distinct edges)
        if features["edge_density"] >= self.logo_min_complexity:
            score += 0.3

        # Color complexity (logos often have multiple colors)
        if features["color_complexity"] > 0.01:
            score += 0.2

        # Extent (logos are compact)
        if features["extent"] >= 0.5:
            score += 0.2

        # Aspect ratio (not too elongated)
        if 0.3 <= features["aspect_ratio"] <= 3.0:
            score += 0.2

        # Size (logos are typically medium-sized)
        if 1000 <= features["area"] <= 50000:
            score += 0.1

        return min(1.0, score)

    def _score_text(self, features: dict) -> float:
        """Score region as text.

        Text typically has:
        - High aspect ratio (wide or tall)
        - Many horizontal edges (lines of text)
        - Small to medium size
        - Lower extent

        Args:
            features: Feature dictionary.

        Returns:
            Confidence score (0.0 to 1.0).
        """
        score = 0.0

        # Aspect ratio (text is usually wide)
        if features["aspect_ratio"] > self.text_aspect_ratio_threshold:
            score += 0.4
        elif features["aspect_ratio"] < (1.0 / self.text_aspect_ratio_threshold):
            score += 0.3  # Vertical text

        # Horizontal edges (text has many horizontal lines)
        if features["horizontal_edges"] > features["vertical_edges"] * 1.2:
            score += 0.3

        # Size (text regions are usually small to medium)
        if 200 <= features["area"] <= 20000:
            score += 0.2

        # Lower extent (text doesn't fill bounding box completely)
        if features["extent"] < 0.7:
            score += 0.1

        return min(1.0, score)

    def _score_shape(self, features: dict) -> float:
        """Score region as geometric shape.

        Shapes typically have:
        - High circularity or regular form
        - Simple edges (low complexity)
        - High extent
        - Balanced aspect ratio

        Args:
            features: Feature dictionary.

        Returns:
            Confidence score (0.0 to 1.0).
        """
        score = 0.0

        # Circularity (circles, squares have high circularity)
        if features["circularity"] >= self.shape_circularity_threshold:
            score += 0.4

        # Low edge complexity (simple shapes)
        if features["edge_density"] < 0.3:
            score += 0.2

        # High extent (shapes fill their bounding box)
        if features["extent"] >= 0.7:
            score += 0.2

        # Balanced aspect ratio (for most shapes)
        if 0.5 <= features["aspect_ratio"] <= 2.0:
            score += 0.2

        return min(1.0, score)

    def _score_image(self, features: dict) -> float:
        """Score region as image/photograph.

        Images typically have:
        - High texture variation
        - Many unique colors
        - Large size
        - Low edge density (compared to logos)

        Args:
            features: Feature dictionary.

        Returns:
            Confidence score (0.0 to 1.0).
        """
        score = 0.0

        # High texture (photos have complex textures)
        if features["texture"] > 50:
            score += 0.3

        # Many colors
        if features["color_complexity"] > 0.05:
            score += 0.3

        # Large size
        if features["area"] > 50000:
            score += 0.2

        # Moderate edge density
        if 0.1 <= features["edge_density"] <= 0.4:
            score += 0.2

        return min(1.0, score)

    def classify_by_histogram(
        self, image: np.ndarray, region: Region
    ) -> Tuple[RegionType, float]:
        """Classify region using color histogram analysis.

        Args:
            image: Original image.
            region: Region to classify.

        Returns:
            Tuple of (RegionType, confidence).
        """
        x, y, w, h = region.bbox
        roi = image[y : y + h, x : x + w]

        if len(roi.shape) != 3:
            return RegionType.UNKNOWN, 0.0

        # Calculate color histogram
        hist_b = cv2.calcHist([roi], [0], None, [256], [0, 256])
        hist_g = cv2.calcHist([roi], [1], None, [256], [0, 256])
        hist_r = cv2.calcHist([roi], [2], None, [256], [0, 256])

        # Normalize
        hist_b = hist_b / np.sum(hist_b)
        hist_g = hist_g / np.sum(hist_g)
        hist_r = hist_r / np.sum(hist_r)

        # Calculate histogram entropy (color diversity)
        entropy = -np.sum([
            np.sum(h * np.log(h + 1e-10)) for h in [hist_b, hist_g, hist_r]
        ])

        # High entropy = complex colors (likely logo or image)
        # Low entropy = simple colors (likely shape)
        if entropy > 5.0:
            return RegionType.LOGO, 0.7
        elif entropy < 2.0:
            return RegionType.SHAPE, 0.6
        else:
            return RegionType.UNKNOWN, 0.3

    def is_logo_like(self, image: np.ndarray, region: Region) -> bool:
        """Quick check if region is logo-like.

        Args:
            image: Original image.
            region: Region to check.

        Returns:
            True if region appears to be a logo.
        """
        region_type, confidence = self.classify_region(image, region)
        return region_type == RegionType.LOGO and confidence >= 0.5

    def is_text_like(self, image: np.ndarray, region: Region) -> bool:
        """Quick check if region is text-like.

        Args:
            image: Original image.
            region: Region to check.

        Returns:
            True if region appears to be text.
        """
        region_type, confidence = self.classify_region(image, region)
        return region_type == RegionType.TEXT and confidence >= 0.5
