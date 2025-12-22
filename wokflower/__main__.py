"""CLI entry point for Wokflower."""
import sys


def main() -> int:
    """Main CLI entry point.

    Returns:
        Exit code (0 for success, non-zero for error).
    """
    print("Wokflower v0.1.0")
    print("Image processing tool for creating decals and stickers")
    print()
    print("CLI interface coming soon!")
    print("For now, use the Python API:")
    print()
    print("  from wokflower import ImageLoader, ContourDetector")
    print("  loader = ImageLoader()")
    print("  image = loader.load('input.png')")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
