"""Contour detection module."""
from typing import List, Tuple, Optional
import cv2
import numpy as np


class ContourDetector:
    """Detect contours in images.

    Uses OpenCV's contour detection algorithms to find shapes and edges.
    """

    def __init__(
        self,
        threshold: int = 127,
        min_area: int = 100,
        max_area: int = 100000,
        blur_kernel: Tuple[int, int] = (5, 5),
    ):
        """Initialize ContourDetector.

        Args:
            threshold: Binary threshold value (0-255).
            min_area: Minimum contour area in pixels.
            max_area: Maximum contour area in pixels.
            blur_kernel: Gaussian blur kernel size (must be odd numbers).
        """
        self.threshold = threshold
        self.min_area = min_area
        self.max_area = max_area
        self.blur_kernel = blur_kernel

    def detect(
        self, image: np.ndarray, preprocess: bool = True
    ) -> List[np.ndarray]:
        """Detect contours in an image.

        Args:
            image: Input image (BGR or grayscale).
            preprocess: Whether to apply preprocessing (blur, threshold).

        Returns:
            List of contours, where each contour is a numpy array of points.
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Preprocess
        if preprocess:
            gray = self._preprocess(gray)

        # Apply binary threshold
        _, binary = cv2.threshold(gray, self.threshold, 255, cv2.THRESH_BINARY)

        # Find contours
        contours, _ = cv2.findContours(
            binary, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE
        )

        # Filter by area
        filtered_contours = self._filter_by_area(contours)

        return filtered_contours

    def _preprocess(self, image: np.ndarray) -> np.ndarray:
        """Apply preprocessing to image.

        Args:
            image: Grayscale image.

        Returns:
            Preprocessed image.
        """
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(image, self.blur_kernel, 0)
        return blurred

    def _filter_by_area(
        self, contours: List[np.ndarray]
    ) -> List[np.ndarray]:
        """Filter contours by area.

        Args:
            contours: List of contours.

        Returns:
            Filtered list of contours.
        """
        filtered = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if self.min_area <= area <= self.max_area:
                filtered.append(contour)
        return filtered

    def get_bounding_boxes(
        self, contours: List[np.ndarray]
    ) -> List[Tuple[int, int, int, int]]:
        """Get bounding boxes for contours.

        Args:
            contours: List of contours.

        Returns:
            List of bounding boxes as (x, y, width, height).
        """
        return [cv2.boundingRect(contour) for contour in contours]
