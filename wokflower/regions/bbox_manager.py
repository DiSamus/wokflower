"""Bounding box management and manipulation."""
from typing import List, Tuple, Optional
from dataclasses import dataclass, field
import numpy as np
import cv2


@dataclass
class BoundingBox:
    """Represents a bounding box with metadata.

    Attributes:
        x: X coordinate of top-left corner.
        y: Y coordinate of top-left corner.
        width: Width of bounding box.
        height: Height of bounding box.
        label: Optional label for the box.
        confidence: Confidence score (0.0 to 1.0).
        color: Color for visualization (BGR tuple).
        metadata: Additional metadata dictionary.
    """

    x: int
    y: int
    width: int
    height: int
    label: str = ""
    confidence: float = 1.0
    color: Tuple[int, int, int] = (0, 255, 0)  # Green
    metadata: dict = field(default_factory=dict)

    @property
    def x2(self) -> int:
        """Right edge x-coordinate."""
        return self.x + self.width

    @property
    def y2(self) -> int:
        """Bottom edge y-coordinate."""
        return self.y + self.height

    @property
    def center(self) -> Tuple[int, int]:
        """Center point of bounding box."""
        return (self.x + self.width // 2, self.y + self.height // 2)

    @property
    def area(self) -> int:
        """Area of bounding box in pixels."""
        return self.width * self.height

    @property
    def aspect_ratio(self) -> float:
        """Aspect ratio (width / height)."""
        return self.width / self.height if self.height > 0 else 0.0

    def to_tuple(self) -> Tuple[int, int, int, int]:
        """Convert to (x, y, width, height) tuple."""
        return (self.x, self.y, self.width, self.height)

    def to_xyxy(self) -> Tuple[int, int, int, int]:
        """Convert to (x1, y1, x2, y2) format."""
        return (self.x, self.y, self.x2, self.y2)

    def contains_point(self, point: Tuple[int, int]) -> bool:
        """Check if point is inside bounding box."""
        px, py = point
        return self.x <= px <= self.x2 and self.y <= py <= self.y2

    def intersects(self, other: "BoundingBox") -> bool:
        """Check if this box intersects with another."""
        return not (
            self.x2 < other.x
            or self.x > other.x2
            or self.y2 < other.y
            or self.y > other.y2
        )

    def expand(self, padding: int) -> "BoundingBox":
        """Create expanded bounding box with padding.

        Args:
            padding: Pixels to add on all sides.

        Returns:
            New expanded BoundingBox.
        """
        return BoundingBox(
            x=self.x - padding,
            y=self.y - padding,
            width=self.width + 2 * padding,
            height=self.height + 2 * padding,
            label=self.label,
            confidence=self.confidence,
            color=self.color,
            metadata=self.metadata.copy(),
        )

    def clip_to_image(self, img_width: int, img_height: int) -> "BoundingBox":
        """Clip bounding box to image boundaries.

        Args:
            img_width: Image width.
            img_height: Image height.

        Returns:
            New clipped BoundingBox.
        """
        x = max(0, self.x)
        y = max(0, self.y)
        x2 = min(img_width, self.x2)
        y2 = min(img_height, self.y2)

        return BoundingBox(
            x=x,
            y=y,
            width=x2 - x,
            height=y2 - y,
            label=self.label,
            confidence=self.confidence,
            color=self.color,
            metadata=self.metadata.copy(),
        )


class BoundingBoxManager:
    """Manage multiple bounding boxes and perform operations on them."""

    def __init__(self) -> None:
        """Initialize BoundingBoxManager."""
        self.boxes: List[BoundingBox] = []

    def add_box(self, box: BoundingBox) -> None:
        """Add a bounding box."""
        self.boxes.append(box)

    def add_boxes(self, boxes: List[BoundingBox]) -> None:
        """Add multiple bounding boxes."""
        self.boxes.extend(boxes)

    def remove_box(self, index: int) -> Optional[BoundingBox]:
        """Remove and return box at index."""
        if 0 <= index < len(self.boxes):
            return self.boxes.pop(index)
        return None

    def clear(self) -> None:
        """Remove all bounding boxes."""
        self.boxes.clear()

    def get_by_label(self, label: str) -> List[BoundingBox]:
        """Get all boxes with specific label."""
        return [box for box in self.boxes if box.label == label]

    def filter_by_size(
        self, min_area: int = 0, max_area: int = float("inf")
    ) -> List[BoundingBox]:
        """Filter boxes by area."""
        return [box for box in self.boxes if min_area <= box.area <= max_area]

    def filter_by_aspect_ratio(
        self, min_ratio: float = 0.0, max_ratio: float = float("inf")
    ) -> List[BoundingBox]:
        """Filter boxes by aspect ratio."""
        return [
            box
            for box in self.boxes
            if min_ratio <= box.aspect_ratio <= max_ratio
        ]

    def merge_overlapping(
        self, iou_threshold: float = 0.5
    ) -> List[BoundingBox]:
        """Merge overlapping bounding boxes using IoU threshold.

        Args:
            iou_threshold: Intersection over Union threshold for merging.

        Returns:
            List of merged bounding boxes.
        """
        if not self.boxes:
            return []

        merged = []
        used = set()

        for i, box1 in enumerate(self.boxes):
            if i in used:
                continue

            # Start with current box
            merged_box = BoundingBox(
                x=box1.x,
                y=box1.y,
                width=box1.width,
                height=box1.height,
                label=box1.label,
                confidence=box1.confidence,
                color=box1.color,
            )

            # Check for overlaps with remaining boxes
            for j, box2 in enumerate(self.boxes[i + 1 :], start=i + 1):
                if j in used:
                    continue

                iou = self._calculate_iou(box1, box2)
                if iou >= iou_threshold:
                    # Merge boxes
                    merged_box = self._merge_two_boxes(merged_box, box2)
                    used.add(j)

            merged.append(merged_box)
            used.add(i)

        return merged

    def _calculate_iou(self, box1: BoundingBox, box2: BoundingBox) -> float:
        """Calculate Intersection over Union between two boxes."""
        # Calculate intersection
        x1 = max(box1.x, box2.x)
        y1 = max(box1.y, box2.y)
        x2 = min(box1.x2, box2.x2)
        y2 = min(box1.y2, box2.y2)

        if x2 < x1 or y2 < y1:
            return 0.0

        intersection = (x2 - x1) * (y2 - y1)
        union = box1.area + box2.area - intersection

        return intersection / union if union > 0 else 0.0

    def _merge_two_boxes(
        self, box1: BoundingBox, box2: BoundingBox
    ) -> BoundingBox:
        """Merge two bounding boxes into one."""
        x = min(box1.x, box2.x)
        y = min(box1.y, box2.y)
        x2 = max(box1.x2, box2.x2)
        y2 = max(box1.y2, box2.y2)

        return BoundingBox(
            x=x,
            y=y,
            width=x2 - x,
            height=y2 - y,
            label=box1.label,
            confidence=max(box1.confidence, box2.confidence),
            color=box1.color,
        )

    def sort_boxes(
        self, by: str = "area", reverse: bool = True
    ) -> List[BoundingBox]:
        """Sort bounding boxes.

        Args:
            by: Sort criteria ("area", "x", "y", "confidence").
            reverse: Sort in descending order if True.

        Returns:
            Sorted list of boxes.
        """
        if by == "area":
            return sorted(self.boxes, key=lambda b: b.area, reverse=reverse)
        elif by == "x":
            return sorted(self.boxes, key=lambda b: b.x, reverse=reverse)
        elif by == "y":
            return sorted(self.boxes, key=lambda b: b.y, reverse=reverse)
        elif by == "confidence":
            return sorted(
                self.boxes, key=lambda b: b.confidence, reverse=reverse
            )
        else:
            return self.boxes.copy()

    def draw_boxes(
        self,
        image: np.ndarray,
        boxes: Optional[List[BoundingBox]] = None,
        thickness: int = 2,
        show_labels: bool = True,
        show_confidence: bool = True,
    ) -> np.ndarray:
        """Draw bounding boxes on image.

        Args:
            image: Input image.
            boxes: Boxes to draw (defaults to all boxes).
            thickness: Line thickness.
            show_labels: Whether to show labels.
            show_confidence: Whether to show confidence scores.

        Returns:
            Image with drawn boxes.
        """
        output = image.copy()
        boxes_to_draw = boxes if boxes is not None else self.boxes

        for box in boxes_to_draw:
            # Draw rectangle
            cv2.rectangle(
                output,
                (box.x, box.y),
                (box.x2, box.y2),
                box.color,
                thickness,
            )

            # Draw label
            if show_labels and box.label:
                label_text = box.label
                if show_confidence:
                    label_text += f" {box.confidence:.2f}"

                # Get text size for background
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.5
                font_thickness = 1
                (text_w, text_h), _ = cv2.getTextSize(
                    label_text, font, font_scale, font_thickness
                )

                # Draw background rectangle
                cv2.rectangle(
                    output,
                    (box.x, box.y - text_h - 5),
                    (box.x + text_w, box.y),
                    box.color,
                    -1,
                )

                # Draw text
                cv2.putText(
                    output,
                    label_text,
                    (box.x, box.y - 5),
                    font,
                    font_scale,
                    (255, 255, 255),
                    font_thickness,
                )

        return output

    def extract_regions(
        self,
        image: np.ndarray,
        boxes: Optional[List[BoundingBox]] = None,
        padding: int = 0,
    ) -> List[np.ndarray]:
        """Extract image regions defined by bounding boxes.

        Args:
            image: Input image.
            boxes: Boxes to extract (defaults to all boxes).
            padding: Padding to add around each region.

        Returns:
            List of extracted image regions.
        """
        boxes_to_extract = boxes if boxes is not None else self.boxes
        regions = []

        img_h, img_w = image.shape[:2]

        for box in boxes_to_extract:
            # Expand and clip box
            expanded = box.expand(padding).clip_to_image(img_w, img_h)

            # Extract region
            region = image[
                expanded.y : expanded.y2, expanded.x : expanded.x2
            ]
            regions.append(region)

        return regions

    def non_maximum_suppression(
        self, iou_threshold: float = 0.3
    ) -> List[BoundingBox]:
        """Apply Non-Maximum Suppression to remove redundant boxes.

        Args:
            iou_threshold: IoU threshold for suppression.

        Returns:
            List of boxes after NMS.
        """
        if not self.boxes:
            return []

        # Sort by confidence
        sorted_boxes = sorted(
            self.boxes, key=lambda b: b.confidence, reverse=True
        )

        kept_boxes = []

        while sorted_boxes:
            # Keep the box with highest confidence
            best_box = sorted_boxes.pop(0)
            kept_boxes.append(best_box)

            # Remove boxes with high overlap
            sorted_boxes = [
                box
                for box in sorted_boxes
                if self._calculate_iou(best_box, box) < iou_threshold
            ]

        return kept_boxes

    def to_dict_list(self) -> List[dict]:
        """Convert all boxes to list of dictionaries."""
        return [
            {
                "x": box.x,
                "y": box.y,
                "width": box.width,
                "height": box.height,
                "label": box.label,
                "confidence": box.confidence,
                "area": box.area,
                "center": box.center,
            }
            for box in self.boxes
        ]

    @classmethod
    def from_regions(cls, regions: List) -> "BoundingBoxManager":
        """Create BoundingBoxManager from list of Region objects.

        Args:
            regions: List of Region objects from RegionDetector.

        Returns:
            New BoundingBoxManager instance.
        """
        manager = cls()
        for region in regions:
            x, y, w, h = region.bbox
            box = BoundingBox(
                x=x,
                y=y,
                width=w,
                height=h,
                label=region.region_type.value if hasattr(region.region_type, 'value') else str(region.region_type),
                confidence=region.confidence,
            )
            manager.add_box(box)
        return manager
