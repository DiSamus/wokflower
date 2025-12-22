"""Vectorization module for converting raster to vector."""
from typing import List, Optional, Tuple
import numpy as np
import cv2

try:
    import pypotrace
    POTRACE_AVAILABLE = True
except ImportError:
    POTRACE_AVAILABLE = False


class Vectorizer:
    """Convert raster images to vector format.

    Uses potrace algorithm to trace bitmap images and generate SVG paths.
    Falls back to contour-based vectorization if pypotrace is not available.
    """

    def __init__(
        self,
        turdsize: int = 2,
        turnpolicy: str = "minority",
        alphamax: float = 1.0,
        opticurve: bool = True,
        opttolerance: float = 0.2,
        simplify_tolerance: float = 1.0,
    ):
        """Initialize Vectorizer.

        Args:
            turdsize: Filter speckles of up to this size.
            turnpolicy: Policy for resolving ambiguities ("minority", "majority",
                       "black", "white", "left", "right").
            alphamax: Corner threshold parameter (0-1.3).
            opticurve: Use curve optimization.
            opttolerance: Curve optimization tolerance.
            simplify_tolerance: Tolerance for contour simplification (Douglas-Peucker).
        """
        self.turdsize = turdsize
        self.turnpolicy = turnpolicy
        self.alphamax = alphamax
        self.opticurve = opticurve
        self.opttolerance = opttolerance
        self.simplify_tolerance = simplify_tolerance

    def vectorize(
        self, image: np.ndarray, use_potrace: bool = True
    ) -> str:
        """Vectorize a binary image.

        Args:
            image: Binary image (black and white) or grayscale.
            use_potrace: Whether to use pypotrace if available.

        Returns:
            SVG path data as string.
        """
        # Ensure binary image
        binary = self._prepare_binary_image(image)
        height, width = binary.shape

        if use_potrace and POTRACE_AVAILABLE:
            return self._vectorize_with_potrace(binary)
        else:
            # Fallback to contour-based method
            contours, _ = cv2.findContours(
                binary, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE
            )
            return self.vectorize_contours(contours, width, height)

    def _vectorize_with_potrace(self, binary: np.ndarray) -> str:
        """Vectorize using pypotrace library.

        Args:
            binary: Binary image (0 or 255).

        Returns:
            SVG content as string.
        """
        height, width = binary.shape

        # Convert to potrace bitmap (expects values > 0 as black)
        # Invert so black pixels (0) become white (255) and vice versa
        inverted = cv2.bitwise_not(binary)
        bitmap = pypotrace.Bitmap(inverted)

        # Trace the bitmap
        path = bitmap.trace(
            turdsize=self.turdsize,
            turnpolicy=self.turnpolicy,
            alphamax=self.alphamax,
            opticurve=self.opticurve,
            opttolerance=self.opttolerance,
        )

        # Generate SVG
        svg_parts = [
            f'<svg width="{width}" height="{height}" '
            'xmlns="http://www.w3.org/2000/svg" '
            'version="1.1">'
        ]

        # Add paths
        for curve in path:
            svg_parts.append(self._curve_to_svg_path(curve))

        svg_parts.append("</svg>")
        return "".join(svg_parts)

    def _curve_to_svg_path(self, curve: "pypotrace.Curve") -> str:
        """Convert a potrace curve to SVG path.

        Args:
            curve: Potrace curve object.

        Returns:
            SVG path element as string.
        """
        path_data = []

        # Start path at first point
        start_point = curve.start_point
        path_data.append(f"M{start_point[0]:.2f},{start_point[1]:.2f}")

        # Add segments
        for segment in curve.segments:
            if segment.is_corner:
                # Corner (line segments)
                c = segment.c
                end = segment.end_point
                path_data.append(f"L{c[0]:.2f},{c[1]:.2f}")
                path_data.append(f"L{end[0]:.2f},{end[1]:.2f}")
            else:
                # Bezier curve
                c1 = segment.c1
                c2 = segment.c2
                end = segment.end_point
                path_data.append(
                    f"C{c1[0]:.2f},{c1[1]:.2f} "
                    f"{c2[0]:.2f},{c2[1]:.2f} "
                    f"{end[0]:.2f},{end[1]:.2f}"
                )

        # Close path
        path_data.append("Z")

        # Determine fill rule
        fill_rule = "evenodd" if curve.sign == "+" else "nonzero"

        return (
            f'<path d="{" ".join(path_data)}" '
            f'fill="black" fill-rule="{fill_rule}" stroke="none"/>'
        )

    def vectorize_contours(
        self,
        contours: List[np.ndarray],
        width: Optional[int] = None,
        height: Optional[int] = None,
        simplify: bool = True,
    ) -> str:
        """Vectorize a list of contours.

        Args:
            contours: List of contour arrays.
            width: SVG width (auto-calculated if None).
            height: SVG height (auto-calculated if None).
            simplify: Whether to simplify contours using Douglas-Peucker.

        Returns:
            SVG path data as string.
        """
        if not contours:
            return '<svg xmlns="http://www.w3.org/2000/svg"></svg>'

        # Calculate dimensions if not provided
        if width is None or height is None:
            all_points = np.vstack(contours)
            x_coords = all_points[:, :, 0]
            y_coords = all_points[:, :, 1]
            width = int(np.max(x_coords)) + 10
            height = int(np.max(y_coords)) + 10

        svg_parts = [
            f'<svg width="{width}" height="{height}" '
            'xmlns="http://www.w3.org/2000/svg">'
        ]

        for contour in contours:
            if len(contour) < 3:
                continue

            # Simplify contour if requested
            if simplify and self.simplify_tolerance > 0:
                contour = cv2.approxPolyDP(
                    contour, self.simplify_tolerance, closed=True
                )

            svg_parts.append(self._contour_to_path(contour))

        svg_parts.append("</svg>")
        return "".join(svg_parts)

    def _contour_to_path(
        self, contour: np.ndarray, use_curves: bool = False
    ) -> str:
        """Convert a single contour to SVG path.

        Args:
            contour: Contour array of shape (n, 1, 2).
            use_curves: Whether to fit curves (experimental).

        Returns:
            SVG path element as string.
        """
        if len(contour) == 0:
            return ""

        # Reshape to (n, 2)
        points = contour.reshape(-1, 2)

        if use_curves and len(points) > 3:
            # Experimental: fit smooth curves
            path_data = self._fit_curves_to_points(points)
        else:
            # Simple line-based path
            path_data = f"M{points[0][0]:.2f},{points[0][1]:.2f}"
            for point in points[1:]:
                path_data += f" L{point[0]:.2f},{point[1]:.2f}"
            path_data += " Z"

        return f'<path d="{path_data}" fill="black" stroke="none"/>'

    def _fit_curves_to_points(self, points: np.ndarray) -> str:
        """Fit smooth curves to points (simplified curve fitting).

        Args:
            points: Array of points (n, 2).

        Returns:
            SVG path data string with curves.
        """
        # Simple quadratic bezier approximation
        path_data = f"M{points[0][0]:.2f},{points[0][1]:.2f}"

        i = 1
        while i < len(points) - 1:
            # Take groups of 3 points
            p0 = points[i - 1]
            p1 = points[i]
            p2 = points[min(i + 1, len(points) - 1)]

            # Use middle point as control point
            path_data += f" Q{p1[0]:.2f},{p1[1]:.2f} {p2[0]:.2f},{p2[1]:.2f}"
            i += 2

        path_data += " Z"
        return path_data

    def _prepare_binary_image(self, image: np.ndarray) -> np.ndarray:
        """Prepare image for vectorization (ensure binary).

        Args:
            image: Input image (grayscale or binary).

        Returns:
            Binary image (0 and 255).
        """
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()

        # Threshold if not already binary
        if len(np.unique(gray)) > 2:
            _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        else:
            binary = gray

        return binary

    @staticmethod
    def is_potrace_available() -> bool:
        """Check if pypotrace is available.

        Returns:
            True if pypotrace can be imported.
        """
        return POTRACE_AVAILABLE
