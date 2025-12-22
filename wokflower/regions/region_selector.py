"""Region selection module for programmatic and interactive selection."""
from typing import List, Tuple, Optional, Callable
import numpy as np
import cv2

from wokflower.regions.region_detector import Region, RegionType
from wokflower.regions.bbox_manager import BoundingBox


class RegionSelector:
    """Select regions programmatically or interactively."""

    def __init__(self) -> None:
        """Initialize RegionSelector."""
        self.selected_regions: List[Region] = []

    def select_by_type(
        self, regions: List[Region], region_type: RegionType
    ) -> List[Region]:
        """Select all regions of a specific type.

        Args:
            regions: List of regions to filter.
            region_type: Type to select.

        Returns:
            List of matching regions.
        """
        return [r for r in regions if r.region_type == region_type]

    def select_by_size(
        self,
        regions: List[Region],
        min_area: int = 0,
        max_area: int = float("inf"),
    ) -> List[Region]:
        """Select regions within size range.

        Args:
            regions: List of regions to filter.
            min_area: Minimum area in pixels.
            max_area: Maximum area in pixels.

        Returns:
            List of matching regions.
        """
        return [r for r in regions if min_area <= r.area <= max_area]

    def select_by_position(
        self,
        regions: List[Region],
        x_range: Optional[Tuple[int, int]] = None,
        y_range: Optional[Tuple[int, int]] = None,
    ) -> List[Region]:
        """Select regions within position range.

        Args:
            regions: List of regions to filter.
            x_range: (min_x, max_x) range or None.
            y_range: (min_y, max_y) range or None.

        Returns:
            List of matching regions.
        """
        filtered = regions

        if x_range:
            min_x, max_x = x_range
            filtered = [
                r for r in filtered if min_x <= r.bbox[0] <= max_x
            ]

        if y_range:
            min_y, max_y = y_range
            filtered = [
                r for r in filtered if min_y <= r.bbox[1] <= max_y
            ]

        return filtered

    def select_by_aspect_ratio(
        self,
        regions: List[Region],
        min_ratio: float = 0.0,
        max_ratio: float = float("inf"),
    ) -> List[Region]:
        """Select regions within aspect ratio range.

        Args:
            regions: List of regions to filter.
            min_ratio: Minimum aspect ratio.
            max_ratio: Maximum aspect ratio.

        Returns:
            List of matching regions.
        """
        filtered = []
        for region in regions:
            aspect_ratio = region.properties.get("aspect_ratio", 0)
            if min_ratio <= aspect_ratio <= max_ratio:
                filtered.append(region)
        return filtered

    def select_by_confidence(
        self, regions: List[Region], min_confidence: float = 0.5
    ) -> List[Region]:
        """Select regions with confidence above threshold.

        Args:
            regions: List of regions to filter.
            min_confidence: Minimum confidence score.

        Returns:
            List of matching regions.
        """
        return [r for r in regions if r.confidence >= min_confidence]

    def select_by_custom_filter(
        self, regions: List[Region], filter_func: Callable[[Region], bool]
    ) -> List[Region]:
        """Select regions using custom filter function.

        Args:
            regions: List of regions to filter.
            filter_func: Function that takes Region and returns bool.

        Returns:
            List of matching regions.
        """
        return [r for r in regions if filter_func(r)]

    def select_largest(
        self, regions: List[Region], n: int = 1
    ) -> List[Region]:
        """Select n largest regions by area.

        Args:
            regions: List of regions.
            n: Number of regions to select.

        Returns:
            List of largest regions.
        """
        sorted_regions = sorted(regions, key=lambda r: r.area, reverse=True)
        return sorted_regions[:n]

    def select_most_confident(
        self, regions: List[Region], n: int = 1
    ) -> List[Region]:
        """Select n regions with highest confidence.

        Args:
            regions: List of regions.
            n: Number of regions to select.

        Returns:
            List of most confident regions.
        """
        sorted_regions = sorted(
            regions, key=lambda r: r.confidence, reverse=True
        )
        return sorted_regions[:n]

    def select_central_regions(
        self,
        regions: List[Region],
        image_width: int,
        image_height: int,
        center_tolerance: float = 0.3,
    ) -> List[Region]:
        """Select regions near image center.

        Args:
            regions: List of regions.
            image_width: Image width.
            image_height: Image height.
            center_tolerance: Distance from center as ratio (0.0 to 1.0).

        Returns:
            List of central regions.
        """
        center_x = image_width / 2
        center_y = image_height / 2
        max_distance = min(image_width, image_height) * center_tolerance

        central = []
        for region in regions:
            x, y, w, h = region.bbox
            region_center_x = x + w / 2
            region_center_y = y + h / 2

            distance = np.sqrt(
                (region_center_x - center_x) ** 2
                + (region_center_y - center_y) ** 2
            )

            if distance <= max_distance:
                central.append(region)

        return central

    def select_by_color(
        self,
        image: np.ndarray,
        regions: List[Region],
        target_color: Tuple[int, int, int],
        tolerance: int = 30,
    ) -> List[Region]:
        """Select regions containing a specific color.

        Args:
            image: Original image (BGR).
            regions: List of regions.
            target_color: Target BGR color.
            tolerance: Color tolerance.

        Returns:
            List of matching regions.
        """
        matching = []

        for region in regions:
            x, y, w, h = region.bbox
            roi = image[y : y + h, x : x + w]

            # Check if target color is present
            lower = np.array([max(0, c - tolerance) for c in target_color])
            upper = np.array([min(255, c + tolerance) for c in target_color])

            mask = cv2.inRange(roi, lower, upper)
            color_pixels = np.count_nonzero(mask)

            # If >10% of region contains target color
            if color_pixels > (w * h * 0.1):
                matching.append(region)

        return matching

    def interactive_select(
        self,
        image: np.ndarray,
        regions: List[Region],
        window_name: str = "Select Regions",
    ) -> List[Region]:
        """Interactive region selection using mouse (for desktop/GUI).

        Note: This requires a display. For CLI usage, use programmatic methods.

        Args:
            image: Image to display.
            regions: List of regions to select from.
            window_name: Window title.

        Returns:
            List of selected regions.
        """
        # This is a simplified implementation
        # Full implementation would require mouse callbacks and event handling

        selected = []
        display = image.copy()

        # Draw all regions
        for idx, region in enumerate(regions):
            x, y, w, h = region.bbox
            color = (0, 255, 0) if region not in selected else (0, 0, 255)
            cv2.rectangle(display, (x, y), (x + w, y + h), color, 2)

            # Add number label
            cv2.putText(
                display,
                str(idx),
                (x, y - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                1,
            )

        # Show instructions
        instructions = "Click regions to select. Press 's' to save, 'q' to quit."
        cv2.putText(
            display,
            instructions,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (255, 255, 255),
            2,
        )

        # Note: Full mouse callback implementation would go here
        # For now, return empty list as this needs GUI support
        print("Interactive selection requires GUI support.")
        print("Use programmatic selection methods for CLI usage.")

        return selected

    def save_selection(
        self, output_path: str, format: str = "json"
    ) -> None:
        """Save selected regions to file.

        Args:
            output_path: Path to save file.
            format: Format ("json" or "txt").
        """
        import json

        if format == "json":
            data = [
                {
                    "bbox": region.bbox,
                    "type": region.region_type.value if hasattr(region.region_type, 'value') else str(region.region_type),
                    "confidence": region.confidence,
                    "area": region.area,
                }
                for region in self.selected_regions
            ]

            with open(output_path, "w") as f:
                json.dump(data, f, indent=2)

        elif format == "txt":
            with open(output_path, "w") as f:
                for i, region in enumerate(self.selected_regions):
                    f.write(f"Region {i + 1}:\n")
                    f.write(f"  BBox: {region.bbox}\n")
                    f.write(f"  Type: {region.region_type}\n")
                    f.write(f"  Confidence: {region.confidence:.2f}\n")
                    f.write(f"  Area: {region.area}\n\n")

    def load_selection(self, input_path: str) -> List[dict]:
        """Load selection from JSON file.

        Args:
            input_path: Path to JSON file.

        Returns:
            List of region dictionaries.
        """
        import json

        with open(input_path, "r") as f:
            return json.load(f)
