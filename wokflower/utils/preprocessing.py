"""Image preprocessing utilities."""
from typing import Tuple, Optional
import numpy as np
import cv2


class ImagePreprocessor:
    """Preprocess images for better contour detection and vectorization."""

    @staticmethod
    def enhance_contrast(
        image: np.ndarray, clip_limit: float = 2.0, tile_grid_size: Tuple[int, int] = (8, 8)
    ) -> np.ndarray:
        """Enhance image contrast using CLAHE (Contrast Limited Adaptive Histogram Equalization).

        Args:
            image: Input image (BGR or grayscale).
            clip_limit: Threshold for contrast limiting.
            tile_grid_size: Size of grid for histogram equalization.

        Returns:
            Contrast-enhanced image.
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Apply CLAHE
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
        enhanced = clahe.apply(gray)

        # Convert back to BGR if input was color
        if len(image.shape) == 3:
            enhanced = cv2.cvtColor(enhanced, cv2.COLOR_GRAY2BGR)

        return enhanced

    @staticmethod
    def remove_noise(
        image: np.ndarray,
        method: str = "bilateral",
        kernel_size: int = 5,
        sigma_color: float = 75,
        sigma_space: float = 75,
    ) -> np.ndarray:
        """Remove noise from image while preserving edges.

        Args:
            image: Input image.
            method: Noise removal method ("bilateral", "gaussian", "median").
            kernel_size: Kernel size for filtering.
            sigma_color: Filter sigma in the color space (bilateral only).
            sigma_space: Filter sigma in the coordinate space (bilateral only).

        Returns:
            Denoised image.
        """
        if method == "bilateral":
            return cv2.bilateralFilter(image, kernel_size, sigma_color, sigma_space)
        elif method == "gaussian":
            return cv2.GaussianBlur(image, (kernel_size, kernel_size), 0)
        elif method == "median":
            return cv2.medianBlur(image, kernel_size)
        else:
            raise ValueError(
                f"Unknown method '{method}'. Use 'bilateral', 'gaussian', or 'median'."
            )

    @staticmethod
    def sharpen(image: np.ndarray, strength: float = 1.0) -> np.ndarray:
        """Sharpen image to enhance edges.

        Args:
            image: Input image.
            strength: Sharpening strength (0.0 to 2.0).

        Returns:
            Sharpened image.
        """
        # Sharpening kernel
        kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]], dtype=np.float32)

        # Apply kernel
        sharpened = cv2.filter2D(image, -1, kernel)

        # Blend with original based on strength
        result = cv2.addWeighted(image, 1 - strength, sharpened, strength, 0)

        return result.astype(np.uint8)

    @staticmethod
    def auto_threshold(
        image: np.ndarray, method: str = "otsu"
    ) -> Tuple[np.ndarray, int]:
        """Automatically threshold image to binary.

        Args:
            image: Input image (grayscale).
            method: Thresholding method ("otsu", "triangle", "adaptive").

        Returns:
            Tuple of (binary image, threshold value used).
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        if method == "otsu":
            threshold, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        elif method == "triangle":
            threshold, binary = cv2.threshold(
                gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_TRIANGLE
            )
        elif method == "adaptive":
            binary = cv2.adaptiveThreshold(
                gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
            )
            threshold = -1  # Adaptive doesn't have a single threshold
        else:
            raise ValueError(
                f"Unknown method '{method}'. Use 'otsu', 'triangle', or 'adaptive'."
            )

        return binary, threshold

    @staticmethod
    def remove_background(
        image: np.ndarray,
        lower_bound: Optional[Tuple[int, int, int]] = None,
        upper_bound: Optional[Tuple[int, int, int]] = None,
    ) -> np.ndarray:
        """Remove background by color range.

        Args:
            image: Input image (BGR).
            lower_bound: Lower BGR bound (defaults to near-white).
            upper_bound: Upper BGR bound (defaults to white).

        Returns:
            Image with background removed (transparent if RGBA, black otherwise).
        """
        if lower_bound is None:
            lower_bound = (200, 200, 200)
        if upper_bound is None:
            upper_bound = (255, 255, 255)

        # Create mask for background
        mask = cv2.inRange(image, np.array(lower_bound), np.array(upper_bound))

        # Invert mask (we want to keep non-background)
        mask_inv = cv2.bitwise_not(mask)

        # Create output image
        if len(image.shape) == 3 and image.shape[2] == 4:
            # RGBA - set alpha channel
            result = image.copy()
            result[:, :, 3] = mask_inv
        else:
            # BGR - create black background
            result = cv2.bitwise_and(image, image, mask=mask_inv)

        return result

    @staticmethod
    def crop_to_content(
        image: np.ndarray, padding: int = 10
    ) -> Tuple[np.ndarray, Tuple[int, int, int, int]]:
        """Crop image to content area (remove empty borders).

        Args:
            image: Input image.
            padding: Padding to add around content (pixels).

        Returns:
            Tuple of (cropped image, bbox as (x, y, width, height)).
        """
        # Convert to grayscale
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Find non-zero regions
        coords = cv2.findNonZero(gray)

        if coords is None:
            # Image is all black, return original
            h, w = image.shape[:2]
            return image, (0, 0, w, h)

        # Get bounding box
        x, y, w, h = cv2.boundingRect(coords)

        # Add padding
        img_h, img_w = image.shape[:2]
        x = max(0, x - padding)
        y = max(0, y - padding)
        w = min(img_w - x, w + 2 * padding)
        h = min(img_h - y, h + 2 * padding)

        # Crop
        cropped = image[y : y + h, x : x + w]

        return cropped, (x, y, w, h)

    @staticmethod
    def morphological_operations(
        image: np.ndarray, operation: str = "close", kernel_size: int = 5, iterations: int = 1
    ) -> np.ndarray:
        """Apply morphological operations to clean up binary images.

        Args:
            image: Input binary image.
            operation: Operation type ("erode", "dilate", "open", "close").
            kernel_size: Size of the structuring element.
            iterations: Number of times to apply the operation.

        Returns:
            Processed image.
        """
        kernel = cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE, (kernel_size, kernel_size)
        )

        if operation == "erode":
            result = cv2.erode(image, kernel, iterations=iterations)
        elif operation == "dilate":
            result = cv2.dilate(image, kernel, iterations=iterations)
        elif operation == "open":
            result = cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel, iterations=iterations)
        elif operation == "close":
            result = cv2.morphologyEx(image, cv2.MORPH_CLOSE, kernel, iterations=iterations)
        else:
            raise ValueError(
                f"Unknown operation '{operation}'. Use 'erode', 'dilate', 'open', or 'close'."
            )

        return result

    @staticmethod
    def invert_colors(image: np.ndarray) -> np.ndarray:
        """Invert image colors.

        Args:
            image: Input image.

        Returns:
            Inverted image.
        """
        return cv2.bitwise_not(image)

    @staticmethod
    def convert_to_grayscale(image: np.ndarray) -> np.ndarray:
        """Convert image to grayscale.

        Args:
            image: Input image (BGR or already grayscale).

        Returns:
            Grayscale image.
        """
        if len(image.shape) == 2:
            return image.copy()
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    @staticmethod
    def resize_proportional(
        image: np.ndarray,
        max_width: Optional[int] = None,
        max_height: Optional[int] = None,
        interpolation: int = cv2.INTER_AREA,
    ) -> np.ndarray:
        """Resize image while maintaining aspect ratio.

        Args:
            image: Input image.
            max_width: Maximum width (None = no limit).
            max_height: Maximum height (None = no limit).
            interpolation: Interpolation method.

        Returns:
            Resized image.
        """
        h, w = image.shape[:2]

        if max_width is None and max_height is None:
            return image.copy()

        # Calculate scaling factor
        scale_w = max_width / w if max_width else float("inf")
        scale_h = max_height / h if max_height else float("inf")
        scale = min(scale_w, scale_h, 1.0)  # Don't upscale

        if scale >= 1.0:
            return image.copy()

        # Calculate new dimensions
        new_w = int(w * scale)
        new_h = int(h * scale)

        return cv2.resize(image, (new_w, new_h), interpolation=interpolation)
