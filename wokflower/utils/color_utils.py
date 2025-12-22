"""Color manipulation and analysis utilities."""
from typing import Tuple, List
import numpy as np
import cv2


def rgb_to_bgr(color: Tuple[int, int, int]) -> Tuple[int, int, int]:
    """Convert RGB to BGR.

    Args:
        color: RGB tuple (r, g, b).

    Returns:
        BGR tuple (b, g, r).
    """
    r, g, b = color
    return (b, g, r)


def bgr_to_rgb(color: Tuple[int, int, int]) -> Tuple[int, int, int]:
    """Convert BGR to RGB.

    Args:
        color: BGR tuple (b, g, r).

    Returns:
        RGB tuple (r, g, b).
    """
    b, g, r = color
    return (r, g, b)


def rgb_to_hex(color: Tuple[int, int, int]) -> str:
    """Convert RGB to hexadecimal color code.

    Args:
        color: RGB tuple (r, g, b).

    Returns:
        Hex color string (e.g., "#FF0000").
    """
    r, g, b = color
    return f"#{r:02x}{g:02x}{b:02x}"


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Convert hexadecimal color code to RGB.

    Args:
        hex_color: Hex color string (e.g., "#FF0000" or "FF0000").

    Returns:
        RGB tuple (r, g, b).
    """
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore


def bgr_to_hex(color: Tuple[int, int, int]) -> str:
    """Convert BGR to hexadecimal color code.

    Args:
        color: BGR tuple (b, g, r).

    Returns:
        Hex color string (e.g., "#FF0000").
    """
    return rgb_to_hex(bgr_to_rgb(color))


def hex_to_bgr(hex_color: str) -> Tuple[int, int, int]:
    """Convert hexadecimal color code to BGR.

    Args:
        hex_color: Hex color string (e.g., "#FF0000" or "FF0000").

    Returns:
        BGR tuple (b, g, r).
    """
    return rgb_to_bgr(hex_to_rgb(hex_color))


def color_distance(color1: Tuple[int, int, int], color2: Tuple[int, int, int]) -> float:
    """Calculate Euclidean distance between two colors.

    Args:
        color1: First color (RGB or BGR).
        color2: Second color (RGB or BGR).

    Returns:
        Distance as float.
    """
    return float(np.linalg.norm(np.array(color1) - np.array(color2)))


def is_grayscale(image: np.ndarray) -> bool:
    """Check if image is grayscale.

    Args:
        image: Input image.

    Returns:
        True if image is grayscale.
    """
    if len(image.shape) == 2:
        return True

    if len(image.shape) == 3:
        # Check if all channels are equal
        b, g, r = cv2.split(image)
        return np.array_equal(b, g) and np.array_equal(g, r)

    return False


def get_average_color(image: np.ndarray, mask: Optional[np.ndarray] = None) -> Tuple[int, int, int]:
    """Get average color of image or masked region.

    Args:
        image: Input image (BGR).
        mask: Optional mask to specify region.

    Returns:
        Average BGR color.
    """
    if mask is not None:
        mean = cv2.mean(image, mask=mask)[:3]
    else:
        mean = cv2.mean(image)[:3]

    return tuple(map(int, mean))  # type: ignore


def quantize_color(
    color: Tuple[int, int, int], palette: List[Tuple[int, int, int]]
) -> Tuple[int, int, int]:
    """Quantize a color to the nearest color in a palette.

    Args:
        color: Input color.
        palette: List of palette colors.

    Returns:
        Nearest palette color.
    """
    if not palette:
        return color

    return min(palette, key=lambda c: color_distance(color, c))


def create_color_palette(
    image: np.ndarray, num_colors: int = 8
) -> List[Tuple[int, int, int]]:
    """Extract color palette from image using k-means.

    Args:
        image: Input image (BGR).
        num_colors: Number of colors to extract.

    Returns:
        List of BGR colors.
    """
    # Reshape to list of pixels
    pixels = image.reshape(-1, 3).astype(np.float32)

    # Apply k-means
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
    _, labels, centers = cv2.kmeans(
        pixels, num_colors, None, criteria, 10, cv2.KMEANS_PP_CENTERS
    )

    # Convert to integers
    palette = [tuple(map(int, center)) for center in centers]

    return palette  # type: ignore


def lighten_color(color: Tuple[int, int, int], factor: float = 0.2) -> Tuple[int, int, int]:
    """Lighten a color.

    Args:
        color: Input BGR color.
        factor: Lightening factor (0.0 to 1.0).

    Returns:
        Lightened BGR color.
    """
    b, g, r = color
    white = 255

    b = int(b + (white - b) * factor)
    g = int(g + (white - g) * factor)
    r = int(r + (white - r) * factor)

    return (
        min(255, max(0, b)),
        min(255, max(0, g)),
        min(255, max(0, r)),
    )


def darken_color(color: Tuple[int, int, int], factor: float = 0.2) -> Tuple[int, int, int]:
    """Darken a color.

    Args:
        color: Input BGR color.
        factor: Darkening factor (0.0 to 1.0).

    Returns:
        Darkened BGR color.
    """
    b, g, r = color

    b = int(b * (1 - factor))
    g = int(g * (1 - factor))
    r = int(r * (1 - factor))

    return (
        min(255, max(0, b)),
        min(255, max(0, g)),
        min(255, max(0, r)),
    )


from typing import Optional
