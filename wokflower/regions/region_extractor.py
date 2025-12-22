"""Region extraction and isolation utilities."""
from typing import List, Tuple, Optional
import numpy as np
import cv2
import os

from wokflower.regions.region_detector import Region
from wokflower.regions.bbox_manager import BoundingBox


class RegionExtractor:
    """Extract and isolate regions from images."""

    @staticmethod
    def extract_region(
        image: np.ndarray,
        bbox: Tuple[int, int, int, int],
        padding: int = 0,
        background_color: Optional[Tuple[int, int, int]] = None,
    ) -> np.ndarray:
        """Extract a region from image.

        Args:
            image: Source image.
            bbox: Bounding box as (x, y, width, height).
            padding: Padding to add around region.
            background_color: Optional background color for padding.

        Returns:
            Extracted region image.
        """
        x, y, w, h = bbox
        img_h, img_w = image.shape[:2]

        # Apply padding
        x1 = max(0, x - padding)
        y1 = max(0, y - padding)
        x2 = min(img_w, x + w + padding)
        y2 = min(img_h, y + h + padding)

        # Extract region
        region = image[y1:y2, x1:x2].copy()

        # Add background if needed (for regions at edges)
        if background_color and padding > 0:
            padded_h = y2 - y1
            padded_w = x2 - x1
            target_h = h + 2 * padding
            target_w = w + 2 * padding

            if padded_h < target_h or padded_w < target_w:
                # Create canvas with background color
                canvas = np.full(
                    (target_h, target_w, 3), background_color, dtype=np.uint8
                )

                # Place region on canvas
                offset_y = padding - (y - y1)
                offset_x = padding - (x - x1)
                canvas[
                    offset_y : offset_y + padded_h,
                    offset_x : offset_x + padded_w,
                ] = region
                region = canvas

        return region

    @staticmethod
    def extract_regions_batch(
        image: np.ndarray,
        regions: List[Region],
        padding: int = 0,
    ) -> List[np.ndarray]:
        """Extract multiple regions from image.

        Args:
            image: Source image.
            regions: List of Region objects.
            padding: Padding around each region.

        Returns:
            List of extracted region images.
        """
        extracted = []
        for region in regions:
            extracted_region = RegionExtractor.extract_region(
                image, region.bbox, padding
            )
            extracted.append(extracted_region)
        return extracted

    @staticmethod
    def isolate_region(
        image: np.ndarray,
        region: Region,
        background_color: Tuple[int, int, int] = (255, 255, 255),
    ) -> np.ndarray:
        """Isolate region by masking everything else.

        Args:
            image: Source image.
            region: Region to isolate.
            background_color: Color for non-region areas.

        Returns:
            Image with only the region visible.
        """
        result = np.full_like(image, background_color)

        if region.mask is not None:
            # Use region's mask
            mask = region.mask
        else:
            # Create mask from bbox
            x, y, w, h = region.bbox
            mask = np.zeros(image.shape[:2], dtype=np.uint8)
            mask[y : y + h, x : x + w] = 255

        # Copy region pixels
        if len(image.shape) == 3:
            result[mask == 255] = image[mask == 255]
        else:
            result[mask == 255] = image[mask == 255]

        return result

    @staticmethod
    def extract_and_clean(
        image: np.ndarray,
        region: Region,
        remove_background: bool = True,
        enhance: bool = True,
    ) -> np.ndarray:
        """Extract region and apply cleaning operations.

        Args:
            image: Source image.
            region: Region to extract.
            remove_background: Remove background around region.
            enhance: Enhance contrast and sharpness.

        Returns:
            Cleaned region image.
        """
        # Extract region
        x, y, w, h = region.bbox
        extracted = image[y : y + h, x : x + w].copy()

        if remove_background and region.mask is not None:
            # Apply mask to remove background
            mask = region.mask[y : y + h, x : x + w]
            if len(extracted.shape) == 3:
                extracted = cv2.bitwise_and(extracted, extracted, mask=mask)
            else:
                extracted = cv2.bitwise_and(extracted, mask)

        if enhance:
            # Enhance contrast
            if len(extracted.shape) == 3:
                lab = cv2.cvtColor(extracted, cv2.COLOR_BGR2LAB)
                l, a, b = cv2.split(lab)
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                l = clahe.apply(l)
                enhanced = cv2.merge([l, a, b])
                extracted = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
            else:
                clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                extracted = clahe.apply(extracted)

            # Sharpen
            kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
            sharpened = cv2.filter2D(extracted, -1, kernel)
            extracted = cv2.addWeighted(extracted, 0.7, sharpened, 0.3, 0)

        return extracted

    @staticmethod
    def save_regions(
        image: np.ndarray,
        regions: List[Region],
        output_dir: str,
        prefix: str = "region",
        format: str = "png",
        padding: int = 5,
    ) -> List[str]:
        """Save extracted regions to files.

        Args:
            image: Source image.
            regions: List of regions to save.
            output_dir: Output directory.
            prefix: Filename prefix.
            format: Image format (png, jpg, etc.).
            padding: Padding around regions.

        Returns:
            List of saved file paths.
        """
        os.makedirs(output_dir, exist_ok=True)
        saved_paths = []

        for idx, region in enumerate(regions):
            # Extract region
            extracted = RegionExtractor.extract_region(
                image, region.bbox, padding
            )

            # Create filename
            region_type = (
                region.region_type.value
                if hasattr(region.region_type, "value")
                else "unknown"
            )
            filename = f"{prefix}_{idx:03d}_{region_type}.{format}"
            filepath = os.path.join(output_dir, filename)

            # Save
            cv2.imwrite(filepath, extracted)
            saved_paths.append(filepath)

        return saved_paths

    @staticmethod
    def create_region_preview(
        image: np.ndarray,
        regions: List[Region],
        show_labels: bool = True,
        highlight_type: Optional[str] = None,
    ) -> np.ndarray:
        """Create preview image with regions highlighted.

        Args:
            image: Source image.
            regions: List of regions.
            show_labels: Whether to show labels.
            highlight_type: Only highlight this region type.

        Returns:
            Preview image with highlighted regions.
        """
        preview = image.copy()

        for region in regions:
            # Filter by type if specified
            if highlight_type:
                region_type = (
                    region.region_type.value
                    if hasattr(region.region_type, "value")
                    else str(region.region_type)
                )
                if region_type != highlight_type:
                    continue

            x, y, w, h = region.bbox

            # Choose color based on region type
            color_map = {
                "logo": (0, 255, 0),  # Green
                "text": (255, 0, 0),  # Blue
                "shape": (0, 165, 255),  # Orange
                "image": (255, 0, 255),  # Magenta
                "unknown": (128, 128, 128),  # Gray
            }

            region_type = (
                region.region_type.value
                if hasattr(region.region_type, "value")
                else "unknown"
            )
            color = color_map.get(region_type, (128, 128, 128))

            # Draw rectangle
            cv2.rectangle(preview, (x, y), (x + w, y + h), color, 2)

            # Draw label
            if show_labels:
                label = f"{region_type} ({region.confidence:.2f})"
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.5
                thickness = 1

                # Get text size
                (text_w, text_h), _ = cv2.getTextSize(
                    label, font, font_scale, thickness
                )

                # Draw background
                cv2.rectangle(
                    preview,
                    (x, y - text_h - 5),
                    (x + text_w, y),
                    color,
                    -1,
                )

                # Draw text
                cv2.putText(
                    preview,
                    label,
                    (x, y - 5),
                    font,
                    font_scale,
                    (255, 255, 255),
                    thickness,
                )

        return preview

    @staticmethod
    def crop_to_regions(
        image: np.ndarray, regions: List[Region], margin: int = 10
    ) -> np.ndarray:
        """Crop image to encompass all regions.

        Args:
            image: Source image.
            regions: List of regions.
            margin: Margin around regions.

        Returns:
            Cropped image.
        """
        if not regions:
            return image.copy()

        # Find bounding box of all regions
        min_x = min(r.bbox[0] for r in regions)
        min_y = min(r.bbox[1] for r in regions)
        max_x = max(r.bbox[0] + r.bbox[2] for r in regions)
        max_y = max(r.bbox[1] + r.bbox[3] for r in regions)

        # Add margin and clip to image bounds
        img_h, img_w = image.shape[:2]
        x1 = max(0, min_x - margin)
        y1 = max(0, min_y - margin)
        x2 = min(img_w, max_x + margin)
        y2 = min(img_h, max_y + margin)

        return image[y1:y2, x1:x2].copy()
