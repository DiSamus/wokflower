"""Logo bank management for storing and organizing clean logos."""
import os
import json
from typing import List, Optional, Dict
from dataclasses import dataclass, asdict
from pathlib import Path
import shutil
import numpy as np
import cv2


@dataclass
class LogoEntry:
    """Represents a logo in the bank.

    Attributes:
        name: Logo name/identifier.
        path: Path to logo file.
        category: Category (e.g., "brands", "custom").
        tags: List of tags for searching.
        description: Optional description.
        metadata: Additional metadata.
    """

    name: str
    path: str
    category: str = "custom"
    tags: List[str] = None
    description: str = ""
    metadata: Dict = None

    def __post_init__(self) -> None:
        """Initialize lists and dicts if not provided."""
        if self.tags is None:
            self.tags = []
        if self.metadata is None:
            self.metadata = {}

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "LogoEntry":
        """Create LogoEntry from dictionary."""
        return cls(**data)


class LogoBank:
    """Manage a library of clean, vectorized logos.

    The logo bank is organized as:
    logo_bank/
    ├── brands/          # Brand logos (Nike, Adidas, etc.)
    ├── custom/          # User custom logos
    ├── templates/       # Template designs
    └── index.json       # Logo index/database
    """

    def __init__(self, bank_path: str = "logo_bank"):
        """Initialize LogoBank.

        Args:
            bank_path: Path to logo bank directory.
        """
        self.bank_path = Path(bank_path)
        self.index_path = self.bank_path / "index.json"
        self.logos: List[LogoEntry] = []

        # Create directory structure
        self._ensure_structure()

        # Load index
        self.load_index()

    def _ensure_structure(self) -> None:
        """Ensure logo bank directory structure exists."""
        categories = ["brands", "custom", "templates"]
        self.bank_path.mkdir(parents=True, exist_ok=True)

        for category in categories:
            (self.bank_path / category).mkdir(exist_ok=True)

    def add_logo(
        self,
        logo_path: str,
        name: str,
        category: str = "custom",
        tags: Optional[List[str]] = None,
        description: str = "",
        copy_to_bank: bool = True,
    ) -> LogoEntry:
        """Add a logo to the bank.

        Args:
            logo_path: Path to source logo file.
            name: Logo name/identifier.
            category: Category (brands/custom/templates).
            tags: List of tags.
            description: Description.
            copy_to_bank: Whether to copy file to bank.

        Returns:
            Created LogoEntry.

        Raises:
            FileNotFoundError: If logo file doesn't exist.
            ValueError: If category is invalid.
        """
        if not os.path.exists(logo_path):
            raise FileNotFoundError(f"Logo file not found: {logo_path}")

        valid_categories = ["brands", "custom", "templates"]
        if category not in valid_categories:
            raise ValueError(
                f"Invalid category '{category}'. Use: {valid_categories}"
            )

        # Generate unique filename
        ext = Path(logo_path).suffix
        safe_name = self._sanitize_filename(name)
        filename = f"{safe_name}{ext}"

        # Destination path
        dest_dir = self.bank_path / category
        dest_path = dest_dir / filename

        # Handle duplicates
        counter = 1
        while dest_path.exists():
            filename = f"{safe_name}_{counter}{ext}"
            dest_path = dest_dir / filename
            counter += 1

        # Copy or reference file
        if copy_to_bank:
            shutil.copy2(logo_path, dest_path)
            relative_path = str(dest_path.relative_to(self.bank_path))
        else:
            relative_path = logo_path

        # Create entry
        entry = LogoEntry(
            name=name,
            path=relative_path,
            category=category,
            tags=tags or [],
            description=description,
        )

        # Calculate and store metadata
        entry.metadata = self._calculate_metadata(str(dest_path))

        self.logos.append(entry)
        self.save_index()

        return entry

    def remove_logo(self, name: str, delete_file: bool = False) -> bool:
        """Remove a logo from the bank.

        Args:
            name: Logo name to remove.
            delete_file: Whether to delete the file.

        Returns:
            True if logo was removed.
        """
        for i, logo in enumerate(self.logos):
            if logo.name == name:
                if delete_file:
                    full_path = self.bank_path / logo.path
                    if full_path.exists():
                        os.remove(full_path)

                self.logos.pop(i)
                self.save_index()
                return True

        return False

    def get_logo(self, name: str) -> Optional[LogoEntry]:
        """Get logo by name.

        Args:
            name: Logo name.

        Returns:
            LogoEntry or None if not found.
        """
        for logo in self.logos:
            if logo.name == name:
                return logo
        return None

    def search_logos(
        self,
        query: str = "",
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> List[LogoEntry]:
        """Search logos by name, category, or tags.

        Args:
            query: Search query (matches name or description).
            category: Filter by category.
            tags: Filter by tags (logo must have at least one).

        Returns:
            List of matching LogoEntry objects.
        """
        results = self.logos.copy()

        # Filter by query
        if query:
            query_lower = query.lower()
            results = [
                logo
                for logo in results
                if query_lower in logo.name.lower()
                or query_lower in logo.description.lower()
            ]

        # Filter by category
        if category:
            results = [logo for logo in results if logo.category == category]

        # Filter by tags
        if tags:
            results = [
                logo
                for logo in results
                if any(tag in logo.tags for tag in tags)
            ]

        return results

    def list_all(self, category: Optional[str] = None) -> List[LogoEntry]:
        """List all logos, optionally filtered by category.

        Args:
            category: Optional category filter.

        Returns:
            List of LogoEntry objects.
        """
        if category:
            return [logo for logo in self.logos if logo.category == category]
        return self.logos.copy()

    def get_logo_path(self, name: str) -> Optional[str]:
        """Get full path to logo file.

        Args:
            name: Logo name.

        Returns:
            Full path to logo file or None.
        """
        logo = self.get_logo(name)
        if logo:
            return str(self.bank_path / logo.path)
        return None

    def load_logo_image(self, name: str) -> Optional[np.ndarray]:
        """Load logo as image array.

        Args:
            name: Logo name.

        Returns:
            Image array or None if not found.
        """
        path = self.get_logo_path(name)
        if path and os.path.exists(path):
            return cv2.imread(path, cv2.IMREAD_UNCHANGED)
        return None

    def save_index(self) -> None:
        """Save logo index to JSON file."""
        data = {
            "version": "1.0",
            "logos": [logo.to_dict() for logo in self.logos],
        }

        with open(self.index_path, "w") as f:
            json.dump(data, f, indent=2)

    def load_index(self) -> None:
        """Load logo index from JSON file."""
        if not self.index_path.exists():
            self.logos = []
            return

        try:
            with open(self.index_path, "r") as f:
                data = json.load(f)

            self.logos = [
                LogoEntry.from_dict(logo_data)
                for logo_data in data.get("logos", [])
            ]
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Warning: Could not load index: {e}")
            self.logos = []

    def export_catalog(self, output_path: str) -> None:
        """Export logo catalog as HTML or markdown.

        Args:
            output_path: Output file path (.html or .md).
        """
        ext = Path(output_path).suffix.lower()

        if ext == ".html":
            self._export_html(output_path)
        elif ext == ".md":
            self._export_markdown(output_path)
        else:
            raise ValueError("Output must be .html or .md")

    def _export_html(self, output_path: str) -> None:
        """Export catalog as HTML."""
        html = [
            "<!DOCTYPE html>",
            "<html><head>",
            "<title>Logo Bank Catalog</title>",
            "<style>",
            "body { font-family: Arial, sans-serif; margin: 20px; }",
            ".logo-card { border: 1px solid #ddd; padding: 15px; margin: 10px; display: inline-block; }",
            ".logo-card img { max-width: 200px; max-height: 200px; }",
            "</style>",
            "</head><body>",
            "<h1>Logo Bank Catalog</h1>",
        ]

        for logo in self.logos:
            html.append('<div class="logo-card">')
            html.append(f"<h3>{logo.name}</h3>")
            html.append(f'<p><strong>Category:</strong> {logo.category}</p>')
            if logo.description:
                html.append(f"<p>{logo.description}</p>")
            if logo.tags:
                html.append(f'<p><strong>Tags:</strong> {", ".join(logo.tags)}</p>')
            html.append("</div>")

        html.append("</body></html>")

        with open(output_path, "w") as f:
            f.write("\n".join(html))

    def _export_markdown(self, output_path: str) -> None:
        """Export catalog as Markdown."""
        md = ["# Logo Bank Catalog\n"]

        # Group by category
        categories = {}
        for logo in self.logos:
            if logo.category not in categories:
                categories[logo.category] = []
            categories[logo.category].append(logo)

        for category, logos in sorted(categories.items()):
            md.append(f"## {category.title()}\n")

            for logo in logos:
                md.append(f"### {logo.name}\n")
                if logo.description:
                    md.append(f"{logo.description}\n")
                if logo.tags:
                    md.append(f"**Tags:** {', '.join(logo.tags)}\n")
                md.append("")

        with open(output_path, "w") as f:
            f.write("\n".join(md))

    def _calculate_metadata(self, logo_path: str) -> dict:
        """Calculate metadata for a logo.

        Args:
            logo_path: Path to logo file.

        Returns:
            Metadata dictionary.
        """
        metadata = {}

        try:
            # File size
            metadata["file_size"] = os.path.getsize(logo_path)

            # Image dimensions
            img = cv2.imread(logo_path, cv2.IMREAD_UNCHANGED)
            if img is not None:
                h, w = img.shape[:2]
                metadata["width"] = w
                metadata["height"] = h
                metadata["aspect_ratio"] = w / h if h > 0 else 0

                # Check if has alpha channel
                metadata["has_alpha"] = len(img.shape) == 3 and img.shape[2] == 4

        except Exception as e:
            metadata["error"] = str(e)

        return metadata

    @staticmethod
    def _sanitize_filename(name: str) -> str:
        """Sanitize filename by removing invalid characters.

        Args:
            name: Original name.

        Returns:
            Sanitized filename.
        """
        # Replace invalid characters with underscore
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            name = name.replace(char, "_")

        # Replace spaces with underscores
        name = name.replace(" ", "_")

        # Remove multiple consecutive underscores
        while "__" in name:
            name = name.replace("__", "_")

        return name.strip("_")

    def get_statistics(self) -> dict:
        """Get statistics about the logo bank.

        Returns:
            Statistics dictionary.
        """
        stats = {
            "total_logos": len(self.logos),
            "by_category": {},
            "total_tags": 0,
            "unique_tags": set(),
        }

        for logo in self.logos:
            # Count by category
            if logo.category not in stats["by_category"]:
                stats["by_category"][logo.category] = 0
            stats["by_category"][logo.category] += 1

            # Count tags
            stats["total_tags"] += len(logo.tags)
            stats["unique_tags"].update(logo.tags)

        stats["unique_tags"] = len(stats["unique_tags"])

        return stats
