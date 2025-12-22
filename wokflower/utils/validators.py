"""Input validation utilities."""
import os
from typing import List
from pathlib import Path


def validate_file_path(path: str, must_exist: bool = True) -> bool:
    """Validate file path.

    Args:
        path: File path to validate.
        must_exist: Whether the file must exist.

    Returns:
        True if valid.

    Raises:
        ValueError: If path is invalid.
        FileNotFoundError: If file doesn't exist and must_exist=True.
    """
    if not path or not isinstance(path, str):
        raise ValueError("Path must be a non-empty string")

    if must_exist and not os.path.exists(path):
        raise FileNotFoundError(f"File not found: {path}")

    if must_exist and not os.path.isfile(path):
        raise ValueError(f"Path is not a file: {path}")

    return True


def validate_image_format(path: str, allowed_formats: List[str] = None) -> bool:
    """Validate image file format.

    Args:
        path: Path to image file.
        allowed_formats: List of allowed extensions (default: common image formats).

    Returns:
        True if valid format.

    Raises:
        ValueError: If format is not allowed.
    """
    if allowed_formats is None:
        allowed_formats = [".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif", ".gif"]

    ext = Path(path).suffix.lower()

    if ext not in allowed_formats:
        raise ValueError(
            f"Unsupported format '{ext}'. Allowed: {', '.join(allowed_formats)}"
        )

    return True


def validate_positive_int(value: int, name: str = "value", min_value: int = 1) -> bool:
    """Validate positive integer.

    Args:
        value: Value to validate.
        name: Name of the parameter (for error messages).
        min_value: Minimum allowed value.

    Returns:
        True if valid.

    Raises:
        ValueError: If value is not a positive integer.
    """
    if not isinstance(value, int):
        raise ValueError(f"{name} must be an integer, got {type(value).__name__}")

    if value < min_value:
        raise ValueError(f"{name} must be >= {min_value}, got {value}")

    return True


def validate_range(
    value: float, name: str = "value", min_val: float = 0.0, max_val: float = 1.0
) -> bool:
    """Validate value is within range.

    Args:
        value: Value to validate.
        name: Name of the parameter (for error messages).
        min_val: Minimum allowed value.
        max_val: Maximum allowed value.

    Returns:
        True if valid.

    Raises:
        ValueError: If value is out of range.
    """
    if not isinstance(value, (int, float)):
        raise ValueError(
            f"{name} must be a number, got {type(value).__name__}"
        )

    if not min_val <= value <= max_val:
        raise ValueError(
            f"{name} must be between {min_val} and {max_val}, got {value}"
        )

    return True


def validate_output_path(path: str, create_dirs: bool = True) -> bool:
    """Validate output file path.

    Args:
        path: Output file path.
        create_dirs: Whether to create parent directories.

    Returns:
        True if valid.

    Raises:
        ValueError: If path is invalid.
    """
    if not path or not isinstance(path, str):
        raise ValueError("Path must be a non-empty string")

    parent_dir = os.path.dirname(path)

    if parent_dir and not os.path.exists(parent_dir):
        if create_dirs:
            os.makedirs(parent_dir, exist_ok=True)
        else:
            raise ValueError(f"Parent directory does not exist: {parent_dir}")

    return True
