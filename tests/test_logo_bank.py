"""Tests for LogoBank module."""
import pytest
import tempfile
import os
import numpy as np
import cv2
from pathlib import Path

from wokflower.logo.logo_bank import LogoBank, LogoEntry


class TestLogoEntry:
    """Test LogoEntry dataclass."""

    def test_create_entry(self) -> None:
        """Test creating LogoEntry."""
        entry = LogoEntry(
            name="test_logo",
            path="brands/test.png",
            category="brands",
        )

        assert entry.name == "test_logo"
        assert entry.path == "brands/test.png"
        assert entry.category == "brands"
        assert entry.tags == []
        assert entry.metadata == {}

    def test_to_dict(self) -> None:
        """Test converting to dictionary."""
        entry = LogoEntry(
            name="test",
            path="test.png",
            category="custom",
            tags=["tag1"],
        )

        data = entry.to_dict()
        assert isinstance(data, dict)
        assert data["name"] == "test"
        assert data["tags"] == ["tag1"]

    def test_from_dict(self) -> None:
        """Test creating from dictionary."""
        data = {
            "name": "test",
            "path": "test.png",
            "category": "custom",
            "tags": [],
            "description": "",
            "metadata": {},
        }

        entry = LogoEntry.from_dict(data)
        assert entry.name == "test"
        assert entry.path == "test.png"


class TestLogoBank:
    """Test LogoBank class."""

    def test_init_creates_structure(self) -> None:
        """Test initialization creates directory structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            bank = LogoBank(bank_path=tmpdir)

            assert os.path.exists(os.path.join(tmpdir, "brands"))
            assert os.path.exists(os.path.join(tmpdir, "custom"))
            assert os.path.exists(os.path.join(tmpdir, "templates"))

    def test_add_logo(self) -> None:
        """Test adding a logo."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create temporary logo file
            logo_path = os.path.join(tmpdir, "test_logo.png")
            img = np.zeros((100, 100, 3), dtype=np.uint8)
            cv2.imwrite(logo_path, img)

            # Create bank
            bank_path = os.path.join(tmpdir, "bank")
            bank = LogoBank(bank_path=bank_path)

            # Add logo
            entry = bank.add_logo(
                logo_path=logo_path,
                name="Test Logo",
                category="custom",
                tags=["test"],
            )

            assert entry.name == "Test Logo"
            assert len(bank.logos) == 1

    def test_search_logos(self) -> None:
        """Test searching logos."""
        with tempfile.TemporaryDirectory() as tmpdir:
            bank = LogoBank(bank_path=tmpdir)

            # Add test entries directly
            bank.logos = [
                LogoEntry(name="Nike", path="brands/nike.png", category="brands", tags=["sports"]),
                LogoEntry(name="My Logo", path="custom/my.png", category="custom", tags=["blue"]),
            ]

            # Search by query
            results = bank.search_logos(query="nike")
            assert len(results) == 1
            assert results[0].name == "Nike"

            # Search by category
            results = bank.search_logos(category="custom")
            assert len(results) == 1

            # Search by tags
            results = bank.search_logos(tags=["sports"])
            assert len(results) == 1

    def test_get_statistics(self) -> None:
        """Test getting statistics."""
        with tempfile.TemporaryDirectory() as tmpdir:
            bank = LogoBank(bank_path=tmpdir)

            bank.logos = [
                LogoEntry(name="Logo1", path="brands/1.png", category="brands", tags=["tag1"]),
                LogoEntry(name="Logo2", path="brands/2.png", category="brands", tags=["tag2"]),
                LogoEntry(name="Logo3", path="custom/3.png", category="custom", tags=["tag1"]),
            ]

            stats = bank.get_statistics()
            assert stats["total_logos"] == 3
            assert stats["by_category"]["brands"] == 2
            assert stats["by_category"]["custom"] == 1
            assert stats["unique_tags"] == 2

    def test_sanitize_filename(self) -> None:
        """Test filename sanitization."""
        result = LogoBank._sanitize_filename("Test Logo: Version 1.0")
        assert "/" not in result
        assert ":" not in result
        assert " " not in result
