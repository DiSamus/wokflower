"""Logo replacement utilities."""
from typing import Tuple, Optional
import numpy as np
import cv2

from wokflower.logo.logo_bank import LogoBank
from wokflower.logo.logo_matcher import LogoMatcher, MatchResult
from wokflower.regions.region_detector import Region


class LogoReplacer:
    """Replace detected logos with clean versions from logo bank."""

    def __init__(
        self,
        logo_bank: LogoBank,
        matcher: Optional[LogoMatcher] = None,
        blend_edges: bool = True,
        match_colors: bool = True,
    ):
        """Initialize LogoReplacer.

        Args:
            logo_bank: LogoBank instance.
            matcher: Optional LogoMatcher (created if not provided).
            blend_edges: Whether to blend edges for seamless replacement.
            match_colors: Whether to match colors of replacement logo.
        """
        self.logo_bank = logo_bank
        self.matcher = matcher or LogoMatcher(logo_bank)
        self.blend_edges = blend_edges
        self.match_colors = match_colors

    def replace_region(
        self,
        image: np.ndarray,
        region: Region,
        replacement_name: Optional[str] = None,
        auto_match: bool = True,
    ) -> Tuple[np.ndarray, Optional[MatchResult]]:
        """Replace a detected region with a clean logo.

        Args:
            image: Source image.
            region: Region to replace.
            replacement_name: Specific logo name to use (or None for auto-match).
            auto_match: Whether to automatically find best match.

        Returns:
            Tuple of (modified image, match_result).
        """
        result = image.copy()

        # Get replacement logo
        if replacement_name:
            # Use specified logo
            replacement = self.logo_bank.load_logo_image(replacement_name)
            match_result = None
        elif auto_match:
            # Auto-match from bank
            x, y, w, h = region.bbox
            region_img = image[y : y + h, x : x + w]

            match_result = self.matcher.find_best_match(region_img)

            if not match_result:
                return result, None  # No match found

            replacement = self.logo_bank.load_logo_image(
                match_result.logo_entry.name
            )
        else:
            return result, None

        if replacement is None:
            return result, None

        # Perform replacement
        result = self._replace_at_position(
            result, replacement, region.bbox, region.mask
        )

        return result, match_result if auto_match else None

    def replace_multiple(
        self,
        image: np.ndarray,
        regions: list,
        auto_match: bool = True,
        min_confidence: float = 0.5,
    ) -> Tuple[np.ndarray, list]:
        """Replace multiple regions in an image.

        Args:
            image: Source image.
            regions: List of Region objects.
            auto_match: Whether to automatically find matches.
            min_confidence: Minimum confidence for replacement.

        Returns:
            Tuple of (modified image, list of match results).
        """
        result = image.copy()
        match_results = []

        for region in regions:
            # Only replace if it's a logo-like region
            if hasattr(region, "region_type") and region.region_type.value != "logo":
                continue

            # Try to replace
            result, match = self.replace_region(
                result, region, auto_match=auto_match
            )

            if match and match.confidence >= min_confidence:
                match_results.append((region, match))

        return result, match_results

    def _replace_at_position(
        self,
        image: np.ndarray,
        replacement: np.ndarray,
        bbox: Tuple[int, int, int, int],
        mask: Optional[np.ndarray] = None,
    ) -> np.ndarray:
        """Replace region at specific position.

        Args:
            image: Source image.
            replacement: Replacement logo image.
            bbox: Target bounding box (x, y, w, h).
            mask: Optional mask for the region.

        Returns:
            Modified image.
        """
        x, y, w, h = bbox
        result = image.copy()

        # Resize replacement to fit bbox
        replacement_resized = cv2.resize(replacement, (w, h))

        # Handle alpha channel if present
        if len(replacement_resized.shape) == 3 and replacement_resized.shape[2] == 4:
            # Has alpha channel
            rgb = replacement_resized[:, :, :3]
            alpha = replacement_resized[:, :, 3] / 255.0

            # Create alpha mask
            alpha_mask = np.stack([alpha] * 3, axis=2)

            # Blend
            roi = result[y : y + h, x : x + w]
            blended = (rgb * alpha_mask + roi * (1 - alpha_mask)).astype(
                np.uint8
            )

            result[y : y + h, x : x + w] = blended

        else:
            # No alpha channel - use mask or direct replacement
            if mask is not None:
                # Use provided mask
                roi_mask = mask[y : y + h, x : x + w]
                result[y : y + h, x : x + w][roi_mask == 255] = (
                    replacement_resized[roi_mask == 255]
                )
            else:
                # Direct replacement
                if self.blend_edges:
                    # Feather edges for smooth blending
                    result[y : y + h, x : x + w] = self._blend_with_feather(
                        result[y : y + h, x : x + w], replacement_resized
                    )
                else:
                    result[y : y + h, x : x + w] = replacement_resized

        return result

    def _blend_with_feather(
        self, background: np.ndarray, foreground: np.ndarray, feather_size: int = 5
    ) -> np.ndarray:
        """Blend foreground into background with feathered edges.

        Args:
            background: Background image.
            foreground: Foreground image.
            feather_size: Size of feather zone in pixels.

        Returns:
            Blended image.
        """
        h, w = foreground.shape[:2]

        # Create feather mask
        mask = np.ones((h, w), dtype=np.float32)

        # Apply feather at edges
        for i in range(feather_size):
            alpha = i / feather_size
            mask[i, :] = alpha
            mask[h - i - 1, :] = alpha
            mask[:, i] = alpha
            mask[:, w - i - 1] = alpha

        # Stack mask for color channels
        if len(foreground.shape) == 3:
            mask = np.stack([mask] * 3, axis=2)

        # Blend
        blended = (foreground * mask + background * (1 - mask)).astype(np.uint8)

        return blended

    def preview_replacement(
        self,
        image: np.ndarray,
        region: Region,
        replacement_name: str,
        side_by_side: bool = True,
    ) -> np.ndarray:
        """Create preview of logo replacement.

        Args:
            image: Source image.
            region: Region to replace.
            replacement_name: Logo to use for replacement.
            side_by_side: Show before/after side by side.

        Returns:
            Preview image.
        """
        # Create replaced version
        replaced, _ = self.replace_region(
            image, region, replacement_name=replacement_name, auto_match=False
        )

        if side_by_side:
            # Combine original and replaced
            preview = np.hstack([image, replaced])

            # Add divider line
            h = preview.shape[0]
            mid = image.shape[1]
            cv2.line(preview, (mid, 0), (mid, h), (0, 0, 255), 2)

            # Add labels
            cv2.putText(
                preview,
                "Original",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 255),
                2,
            )
            cv2.putText(
                preview,
                "Replaced",
                (mid + 10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (255, 255, 255),
                2,
            )

            return preview
        else:
            return replaced

    def replace_with_highlight(
        self,
        image: np.ndarray,
        regions: list,
        highlight_color: Tuple[int, int, int] = (0, 255, 0),
    ) -> np.ndarray:
        """Replace logos and highlight the replacements.

        Args:
            image: Source image.
            regions: List of regions.
            highlight_color: BGR color for highlighting.

        Returns:
            Image with replaced and highlighted logos.
        """
        result, matches = self.replace_multiple(image, regions)

        # Highlight replaced regions
        for region, match in matches:
            x, y, w, h = region.bbox
            cv2.rectangle(result, (x, y), (x + w, y + h), highlight_color, 2)

            # Add label
            label = f"{match.logo_entry.name} ({match.confidence:.2f})"
            cv2.putText(
                result,
                label,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                highlight_color,
                1,
            )

        return result
