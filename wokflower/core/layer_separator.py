"""Layer separation module."""
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import numpy as np
import cv2


@dataclass
class ColorLayer:
    """Represents a color layer in an image.

    Attributes:
        color: BGR color tuple.
        mask: Binary mask indicating pixels of this color.
        layer: Extracted layer image.
        pixel_count: Number of pixels in this layer.
    """

    color: Tuple[int, int, int]
    mask: np.ndarray
    layer: np.ndarray
    pixel_count: int


class LayerSeparator:
    """Separate image into layers by color or contour.

    Useful for multi-color printing and vinyl cutting.
    """

    def __init__(
        self,
        num_colors: int = 3,
        color_tolerance: int = 30,
        min_layer_size: int = 100,
    ):
        """Initialize LayerSeparator.

        Args:
            num_colors: Number of color layers to separate.
            color_tolerance: Tolerance for color matching (0-255).
            min_layer_size: Minimum number of pixels for a valid layer.
        """
        self.num_colors = num_colors
        self.color_tolerance = color_tolerance
        self.min_layer_size = min_layer_size

    def separate_by_color(
        self, image: np.ndarray, return_objects: bool = False
    ) -> Dict[str, np.ndarray] | List[ColorLayer]:
        """Separate image into color layers using k-means clustering.

        Args:
            image: Input image (BGR).
            return_objects: Return ColorLayer objects instead of dict.

        Returns:
            Dictionary mapping color names to layer images, or list of ColorLayer objects.
        """
        # Get dominant colors
        colors = self.get_dominant_colors(image)

        # Create quantized image (posterized)
        quantized = self._quantize_colors(image, colors)

        # Extract layers for each color
        color_layers = []
        height, width = image.shape[:2]

        for i, color in enumerate(colors):
            # Create mask for this color
            mask = self._create_color_mask(quantized, color)

            # Count pixels
            pixel_count = np.count_nonzero(mask)

            # Skip if layer is too small
            if pixel_count < self.min_layer_size:
                continue

            # Extract layer
            if len(image.shape) == 3:
                layer = cv2.bitwise_and(image, image, mask=mask)
            else:
                layer = cv2.bitwise_and(image, image, mask=mask)

            color_layers.append(
                ColorLayer(
                    color=color, mask=mask, layer=layer, pixel_count=pixel_count
                )
            )

        if return_objects:
            return color_layers

        # Convert to dictionary
        layers_dict = {}
        for i, cl in enumerate(color_layers):
            color_name = self._color_to_name(cl.color)
            layers_dict[f"{i}_{color_name}"] = cl.layer

        return layers_dict

    def separate_by_contour(
        self,
        image: np.ndarray,
        contours: List[np.ndarray],
        include_metadata: bool = False,
    ) -> List[np.ndarray] | List[Dict]:
        """Separate image into layers based on contours.

        Args:
            image: Input image.
            contours: List of contours.
            include_metadata: Include bounding box and area info.

        Returns:
            List of layer images, or list of dicts with metadata.
        """
        layers = []
        height, width = image.shape[:2]

        for idx, contour in enumerate(contours):
            # Create mask for this contour
            mask = np.zeros((height, width), dtype=np.uint8)
            cv2.drawContours(mask, [contour], -1, 255, -1)

            # Extract layer
            if len(image.shape) == 3:
                layer = cv2.bitwise_and(image, image, mask=mask)
            else:
                layer = cv2.bitwise_and(image, image, mask=mask)

            if include_metadata:
                # Get bounding box and area
                x, y, w, h = cv2.boundingRect(contour)
                area = cv2.contourArea(contour)

                layers.append(
                    {
                        "index": idx,
                        "layer": layer,
                        "mask": mask,
                        "contour": contour,
                        "bbox": (x, y, w, h),
                        "area": area,
                    }
                )
            else:
                layers.append(layer)

        return layers

    def separate_by_hue(
        self, image: np.ndarray, hue_ranges: Optional[List[Tuple[int, int]]] = None
    ) -> Dict[str, np.ndarray]:
        """Separate image by hue ranges (useful for colored designs).

        Args:
            image: Input image (BGR).
            hue_ranges: List of (lower_hue, upper_hue) tuples in degrees (0-180).
                       If None, automatically divides hue space.

        Returns:
            Dictionary mapping hue range names to layer images.
        """
        # Convert to HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        if hue_ranges is None:
            # Divide hue space equally
            hue_step = 180 // self.num_colors
            hue_ranges = [
                (i * hue_step, (i + 1) * hue_step)
                for i in range(self.num_colors)
            ]

        layers = {}

        for i, (lower_hue, upper_hue) in enumerate(hue_ranges):
            # Create mask for this hue range
            lower = np.array([lower_hue, 50, 50])  # Min saturation and value
            upper = np.array([upper_hue, 255, 255])
            mask = cv2.inRange(hsv, lower, upper)

            # Extract layer
            layer = cv2.bitwise_and(image, image, mask=mask)

            hue_name = f"hue_{lower_hue}to{upper_hue}"
            layers[hue_name] = layer

        return layers

    def get_dominant_colors(
        self, image: np.ndarray, k: Optional[int] = None
    ) -> List[Tuple[int, int, int]]:
        """Get dominant colors in the image using k-means clustering.

        Args:
            image: Input image (BGR).
            k: Number of colors to extract. Defaults to self.num_colors.

        Returns:
            List of dominant colors as BGR tuples, sorted by frequency.
        """
        if k is None:
            k = self.num_colors

        # Reshape image to list of pixels
        pixels = image.reshape(-1, 3).astype(np.float32)

        # Apply k-means
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
        _, labels, centers = cv2.kmeans(
            pixels, k, None, criteria, 10, cv2.KMEANS_PP_CENTERS
        )

        # Convert centers to integers
        colors = [tuple(map(int, center)) for center in centers]

        # Sort by frequency
        unique, counts = np.unique(labels, return_counts=True)
        sorted_indices = np.argsort(-counts)  # Descending order
        colors = [colors[i] for i in sorted_indices]

        return colors

    def _quantize_colors(
        self, image: np.ndarray, colors: List[Tuple[int, int, int]]
    ) -> np.ndarray:
        """Quantize image to given colors (posterize).

        Args:
            image: Input image (BGR).
            colors: List of BGR colors to quantize to.

        Returns:
            Quantized image.
        """
        quantized = np.zeros_like(image)
        height, width = image.shape[:2]

        for y in range(height):
            for x in range(width):
                pixel = image[y, x]
                # Find closest color
                closest_color = min(
                    colors, key=lambda c: np.linalg.norm(pixel - np.array(c))
                )
                quantized[y, x] = closest_color

        return quantized

    def _create_color_mask(
        self, image: np.ndarray, target_color: Tuple[int, int, int]
    ) -> np.ndarray:
        """Create binary mask for pixels matching target color.

        Args:
            image: Input image (BGR).
            target_color: Target BGR color.

        Returns:
            Binary mask (0 or 255).
        """
        # Calculate color distance
        target = np.array(target_color, dtype=np.float32)
        diff = np.linalg.norm(image.astype(np.float32) - target, axis=2)

        # Create mask where distance is below tolerance
        mask = (diff < self.color_tolerance).astype(np.uint8) * 255

        return mask

    def _color_to_name(self, color: Tuple[int, int, int]) -> str:
        """Convert BGR color to human-readable name.

        Args:
            color: BGR color tuple.

        Returns:
            Color name string.
        """
        b, g, r = color

        # Simple heuristic for color naming
        if r > 200 and g < 100 and b < 100:
            return "red"
        elif r < 100 and g > 200 and b < 100:
            return "green"
        elif r < 100 and g < 100 and b > 200:
            return "blue"
        elif r > 200 and g > 200 and b < 100:
            return "yellow"
        elif r > 200 and g < 100 and b > 200:
            return "magenta"
        elif r < 100 and g > 200 and b > 200:
            return "cyan"
        elif r > 200 and g > 200 and b > 200:
            return "white"
        elif r < 50 and g < 50 and b < 50:
            return "black"
        else:
            return f"rgb{r}_{g}_{b}"

    def merge_similar_layers(
        self, layers: List[ColorLayer], color_threshold: float = 30.0
    ) -> List[ColorLayer]:
        """Merge layers with similar colors.

        Args:
            layers: List of ColorLayer objects.
            color_threshold: Maximum color distance to consider similar.

        Returns:
            List of merged ColorLayer objects.
        """
        if not layers:
            return []

        merged = [layers[0]]

        for layer in layers[1:]:
            # Check if similar to any existing merged layer
            found_similar = False
            for m_layer in merged:
                color_dist = np.linalg.norm(
                    np.array(layer.color) - np.array(m_layer.color)
                )
                if color_dist < color_threshold:
                    # Merge this layer into existing one
                    m_layer.mask = cv2.bitwise_or(m_layer.mask, layer.mask)
                    m_layer.layer = cv2.bitwise_or(m_layer.layer, layer.layer)
                    m_layer.pixel_count += layer.pixel_count
                    found_similar = True
                    break

            if not found_similar:
                merged.append(layer)

        return merged
