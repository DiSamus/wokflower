"""Logo matching and similarity detection."""
from typing import List, Tuple, Optional
from dataclasses import dataclass
import numpy as np
import cv2

from wokflower.logo.logo_bank import LogoBank, LogoEntry


@dataclass
class MatchResult:
    """Result of logo matching.

    Attributes:
        logo_entry: Matched logo from bank.
        similarity_score: Similarity score (0.0 to 1.0).
        match_type: Type of match ("orb", "template", "histogram", "combined").
        keypoint_matches: Number of keypoint matches (if applicable).
        confidence: Overall confidence (0.0 to 1.0).
    """

    logo_entry: LogoEntry
    similarity_score: float
    match_type: str = "combined"
    keypoint_matches: int = 0
    confidence: float = 0.0


class LogoMatcher:
    """Match detected logos against logo bank using multiple techniques."""

    def __init__(
        self,
        logo_bank: LogoBank,
        min_similarity: float = 0.3,
        use_orb: bool = True,
        use_template: bool = True,
        use_histogram: bool = True,
    ):
        """Initialize LogoMatcher.

        Args:
            logo_bank: LogoBank instance.
            min_similarity: Minimum similarity score to consider a match.
            use_orb: Use ORB feature matching.
            use_template: Use template matching.
            use_histogram: Use histogram comparison.
        """
        self.logo_bank = logo_bank
        self.min_similarity = min_similarity
        self.use_orb = use_orb
        self.use_template = use_template
        self.use_histogram = use_histogram

        # Initialize ORB detector
        if self.use_orb:
            self.orb = cv2.ORB_create(nfeatures=500)
            self.bf_matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

    def find_matches(
        self,
        query_image: np.ndarray,
        top_k: int = 5,
        category: Optional[str] = None,
    ) -> List[MatchResult]:
        """Find matching logos in the bank.

        Args:
            query_image: Query logo image.
            top_k: Number of top matches to return.
            category: Optional category filter.

        Returns:
            List of MatchResult objects, sorted by similarity.
        """
        # Get candidate logos from bank
        candidates = self.logo_bank.list_all(category=category)

        if not candidates:
            return []

        matches = []

        for logo_entry in candidates:
            # Load bank logo
            bank_logo = self.logo_bank.load_logo_image(logo_entry.name)
            if bank_logo is None:
                continue

            # Calculate similarity
            similarity = self._calculate_similarity(query_image, bank_logo)

            if similarity >= self.min_similarity:
                # Determine confidence based on similarity and match type
                confidence = self._calculate_confidence(similarity)

                match = MatchResult(
                    logo_entry=logo_entry,
                    similarity_score=similarity,
                    match_type="combined",
                    confidence=confidence,
                )
                matches.append(match)

        # Sort by similarity (descending)
        matches.sort(key=lambda m: m.similarity_score, reverse=True)

        return matches[:top_k]

    def find_best_match(
        self, query_image: np.ndarray, category: Optional[str] = None
    ) -> Optional[MatchResult]:
        """Find single best matching logo.

        Args:
            query_image: Query logo image.
            category: Optional category filter.

        Returns:
            Best MatchResult or None if no matches.
        """
        matches = self.find_matches(query_image, top_k=1, category=category)
        return matches[0] if matches else None

    def _calculate_similarity(
        self, img1: np.ndarray, img2: np.ndarray
    ) -> float:
        """Calculate overall similarity between two images.

        Args:
            img1: First image.
            img2: Second image.

        Returns:
            Similarity score (0.0 to 1.0).
        """
        scores = []
        weights = []

        # ORB feature matching
        if self.use_orb:
            orb_score = self._orb_similarity(img1, img2)
            if orb_score is not None:
                scores.append(orb_score)
                weights.append(0.4)  # Higher weight for feature matching

        # Template matching
        if self.use_template:
            template_score = self._template_similarity(img1, img2)
            if template_score is not None:
                scores.append(template_score)
                weights.append(0.3)

        # Histogram comparison
        if self.use_histogram:
            hist_score = self._histogram_similarity(img1, img2)
            if hist_score is not None:
                scores.append(hist_score)
                weights.append(0.3)

        # Weighted average
        if not scores:
            return 0.0

        # Normalize weights
        total_weight = sum(weights)
        normalized_weights = [w / total_weight for w in weights]

        # Calculate weighted score
        similarity = sum(
            score * weight
            for score, weight in zip(scores, normalized_weights)
        )

        return min(1.0, max(0.0, similarity))

    def _orb_similarity(
        self, img1: np.ndarray, img2: np.ndarray
    ) -> Optional[float]:
        """Calculate similarity using ORB features.

        Args:
            img1: First image.
            img2: Second image.

        Returns:
            Similarity score or None if detection fails.
        """
        try:
            # Convert to grayscale
            gray1 = (
                cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
                if len(img1.shape) == 3
                else img1
            )
            gray2 = (
                cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
                if len(img2.shape) == 3
                else img2
            )

            # Detect keypoints and descriptors
            kp1, des1 = self.orb.detectAndCompute(gray1, None)
            kp2, des2 = self.orb.detectAndCompute(gray2, None)

            if des1 is None or des2 is None or len(kp1) == 0 or len(kp2) == 0:
                return None

            # Match features
            matches = self.bf_matcher.match(des1, des2)

            if not matches:
                return 0.0

            # Calculate similarity based on matches
            # Good matches are those with small distance
            good_matches = [m for m in matches if m.distance < 50]

            # Normalize by number of keypoints
            max_features = max(len(kp1), len(kp2))
            similarity = len(good_matches) / max_features if max_features > 0 else 0.0

            return min(1.0, similarity * 2)  # Scale up slightly

        except Exception:
            return None

    def _template_similarity(
        self, img1: np.ndarray, img2: np.ndarray
    ) -> Optional[float]:
        """Calculate similarity using template matching.

        Args:
            img1: First image (query).
            img2: Second image (template).

        Returns:
            Similarity score or None if matching fails.
        """
        try:
            # Convert to grayscale
            gray1 = (
                cv2.cvtColor(img1, cv2.COLOR_BGR2GRAY)
                if len(img1.shape) == 3
                else img1
            )
            gray2 = (
                cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
                if len(img2.shape) == 3
                else img2
            )

            # Resize template to match query size (approximately)
            h1, w1 = gray1.shape
            h2, w2 = gray2.shape

            # Try different scales
            best_match = 0.0

            for scale in [0.5, 0.75, 1.0, 1.25, 1.5]:
                new_h = int(h2 * scale)
                new_w = int(w2 * scale)

                # Skip if template would be larger than query
                if new_h > h1 or new_w > w1:
                    continue

                resized_template = cv2.resize(gray2, (new_w, new_h))

                # Template matching
                result = cv2.matchTemplate(
                    gray1, resized_template, cv2.TM_CCOEFF_NORMED
                )

                _, max_val, _, _ = cv2.minMaxLoc(result)
                best_match = max(best_match, max_val)

            return best_match

        except Exception:
            return None

    def _histogram_similarity(
        self, img1: np.ndarray, img2: np.ndarray
    ) -> Optional[float]:
        """Calculate similarity using color histograms.

        Args:
            img1: First image.
            img2: Second image.

        Returns:
            Similarity score or None if comparison fails.
        """
        try:
            # Convert to same color space
            if len(img1.shape) == 2:
                img1 = cv2.cvtColor(img1, cv2.COLOR_GRAY2BGR)
            if len(img2.shape) == 2:
                img2 = cv2.cvtColor(img2, cv2.COLOR_GRAY2BGR)

            # Calculate histograms
            hist1 = cv2.calcHist([img1], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3)
            hist2 = cv2.calcHist([img2], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3)

            # Normalize
            hist1 = cv2.normalize(hist1, hist1).flatten()
            hist2 = cv2.normalize(hist2, hist2).flatten()

            # Compare using correlation
            similarity = cv2.compareHist(
                hist1.reshape(-1, 1),
                hist2.reshape(-1, 1),
                cv2.HISTCMP_CORREL,
            )

            # Correlation returns -1 to 1, convert to 0 to 1
            return (similarity + 1.0) / 2.0

        except Exception:
            return None

    def _calculate_confidence(self, similarity: float) -> float:
        """Calculate confidence score based on similarity.

        Args:
            similarity: Similarity score.

        Returns:
            Confidence score (0.0 to 1.0).
        """
        # Map similarity to confidence with threshold
        if similarity < self.min_similarity:
            return 0.0
        elif similarity > 0.8:
            return 1.0
        else:
            # Linear interpolation between min_similarity and 0.8
            return (similarity - self.min_similarity) / (
                0.8 - self.min_similarity
            )

    def match_region_to_bank(
        self, image: np.ndarray, bbox: Tuple[int, int, int, int], top_k: int = 3
    ) -> List[MatchResult]:
        """Match a region of an image to logo bank.

        Args:
            image: Source image.
            bbox: Bounding box as (x, y, width, height).
            top_k: Number of top matches to return.

        Returns:
            List of MatchResult objects.
        """
        x, y, w, h = bbox

        # Extract region
        region = image[y : y + h, x : x + w]

        # Find matches
        return self.find_matches(region, top_k=top_k)

    def batch_match(
        self, regions: List[np.ndarray], top_k: int = 3
    ) -> List[List[MatchResult]]:
        """Match multiple regions in batch.

        Args:
            regions: List of region images.
            top_k: Number of top matches per region.

        Returns:
            List of match results for each region.
        """
        results = []
        for region in regions:
            matches = self.find_matches(region, top_k=top_k)
            results.append(matches)
        return results
