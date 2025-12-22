"""Image loading and validation module."""
import os
from typing import Optional
import cv2
import numpy as np
from PIL import Image


class ImageLoader:
    """Load and validate images for processing.

    Handles image file I/O, format validation, and basic preprocessing.
    """

    SUPPORTED_FORMATS = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif"}

    def __init__(self, max_size: Optional[int] = None):
        """Initialize ImageLoader.

        Args:
            max_size: Maximum image dimension (width or height) in pixels.
                     Images larger than this will be resized. None = no limit.
        """
        self.max_size = max_size

    def load(self, path: str) -> np.ndarray:
        """Load an image from file.

        Args:
            path: Path to the image file.

        Returns:
            Image as numpy array in BGR format (OpenCV convention).

        Raises:
            FileNotFoundError: If the image file doesn't exist.
            ValueError: If the file cannot be read or has invalid format.
        """
        if not os.path.exists(path):
            raise FileNotFoundError(f"Image not found: {path}")

        # Validate file extension
        ext = os.path.splitext(path)[1].lower()
        if ext not in self.SUPPORTED_FORMATS:
            raise ValueError(
                f"Unsupported format {ext}. "
                f"Supported: {', '.join(self.SUPPORTED_FORMATS)}"
            )

        # Load image
        image = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        if image is None:
            raise ValueError(f"Unable to read image: {path}")

        # Resize if needed
        if self.max_size is not None:
            image = self._resize_if_needed(image)

        return image

    def _resize_if_needed(self, image: np.ndarray) -> np.ndarray:
        """Resize image if it exceeds max_size.

        Args:
            image: Input image.

        Returns:
            Resized image or original if within size limit.
        """
        height, width = image.shape[:2]
        max_dim = max(height, width)

        if max_dim > self.max_size:  # type: ignore
            scale = self.max_size / max_dim  # type: ignore
            new_width = int(width * scale)
            new_height = int(height * scale)
            return cv2.resize(image, (new_width, new_height), cv2.INTER_AREA)

        return image

    def validate_image(self, image: np.ndarray) -> bool:
        """Validate image data.

        Args:
            image: Image to validate.

        Returns:
            True if image is valid.

        Raises:
            ValueError: If image is invalid.
        """
        if image is None or image.size == 0:
            raise ValueError("Image is empty")

        if len(image.shape) not in (2, 3):
            raise ValueError(f"Invalid image shape: {image.shape}")

        return True
