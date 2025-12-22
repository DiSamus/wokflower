"""CLI commands for Wokflower."""
import os
import sys
from pathlib import Path
import click
import cv2

from wokflower.core.image_loader import ImageLoader
from wokflower.core.contour_detector import ContourDetector
from wokflower.core.vectorizer import Vectorizer
from wokflower.core.layer_separator import LayerSeparator
from wokflower.core.exporter import Exporter
from wokflower.utils.preprocessing import ImagePreprocessor


@click.group()
@click.version_option(version="0.1.0")
def cli() -> None:
    """Wokflower - Image processing tool for creating decals and stickers.

    Transform raster images into clean, print-ready artwork.
    """
    pass


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option(
    "-o",
    "--output",
    type=click.Path(),
    required=True,
    help="Output SVG file path",
)
@click.option(
    "--threshold",
    type=int,
    default=127,
    help="Binary threshold value (0-255)",
)
@click.option(
    "--enhance-contrast",
    is_flag=True,
    help="Enhance image contrast before processing",
)
@click.option(
    "--denoise",
    is_flag=True,
    help="Remove noise from image",
)
def process(
    input_path: str,
    output: str,
    threshold: int,
    enhance_contrast: bool,
    denoise: bool,
) -> None:
    """Process an image and export to SVG.

    Basic workflow: load → preprocess → detect contours → vectorize → export
    """
    click.echo(f"Processing: {input_path}")

    try:
        # Load image
        loader = ImageLoader()
        image = loader.load(input_path)
        click.echo(f"✓ Loaded image: {image.shape[1]}x{image.shape[0]}")

        # Preprocess
        preprocessor = ImagePreprocessor()
        if enhance_contrast:
            click.echo("  Enhancing contrast...")
            image = preprocessor.enhance_contrast(image)

        if denoise:
            click.echo("  Removing noise...")
            image = preprocessor.remove_noise(image)

        # Detect contours
        click.echo("  Detecting contours...")
        detector = ContourDetector(threshold=threshold)
        contours = detector.detect(image)
        click.echo(f"✓ Found {len(contours)} contours")

        # Vectorize
        click.echo("  Vectorizing...")
        vectorizer = Vectorizer()
        h, w = image.shape[:2]
        svg_data = vectorizer.vectorize_contours(contours, w, h)

        # Export
        click.echo(f"  Saving to: {output}")
        exporter = Exporter()
        exporter.save_svg(svg_data, output)

        click.echo(f"✓ Done! Saved to {output}")

    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option(
    "-o",
    "--output-dir",
    type=click.Path(),
    default="layers",
    help="Output directory for layers",
)
@click.option(
    "--num-colors",
    type=int,
    default=3,
    help="Number of color layers to separate",
)
@click.option(
    "--format",
    type=click.Choice(["svg", "png", "both"]),
    default="svg",
    help="Output format",
)
def separate(
    input_path: str,
    output_dir: str,
    num_colors: int,
    format: str,
) -> None:
    """Separate image into color layers for multi-color printing."""
    click.echo(f"Separating: {input_path} into {num_colors} layers")

    try:
        # Load image
        loader = ImageLoader()
        image = loader.load(input_path)

        # Separate layers
        click.echo("  Analyzing colors...")
        separator = LayerSeparator(num_colors=num_colors)
        layers = separator.separate_by_color(image)

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Export each layer
        exporter = Exporter()
        vectorizer = Vectorizer()

        for layer_name, layer_img in layers.items():
            click.echo(f"  Exporting layer: {layer_name}")

            # Detect contours in this layer
            detector = ContourDetector()
            contours = detector.detect(layer_img)

            if format in ("svg", "both"):
                # Export as SVG
                h, w = layer_img.shape[:2]
                svg_data = vectorizer.vectorize_contours(contours, w, h)
                svg_path = os.path.join(output_dir, f"{layer_name}.svg")
                exporter.save_svg(svg_data, svg_path)

            if format in ("png", "both"):
                # Export as PNG
                png_path = os.path.join(output_dir, f"{layer_name}.png")
                exporter.save_png(layer_img, png_path)

        click.echo(f"✓ Done! Layers saved to {output_dir}/")

    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option(
    "--threshold",
    type=int,
    default=127,
    help="Detection threshold (0-255)",
)
@click.option(
    "--min-area",
    type=int,
    default=100,
    help="Minimum contour area",
)
def detect(input_path: str, threshold: int, min_area: int) -> None:
    """Detect and display contours in an image."""
    click.echo(f"Detecting contours in: {input_path}")

    try:
        # Load image
        loader = ImageLoader()
        image = loader.load(input_path)

        # Detect contours
        detector = ContourDetector(threshold=threshold, min_area=min_area)
        contours = detector.detect(image)

        click.echo(f"\n✓ Found {len(contours)} contours")

        # Show statistics
        if contours:
            areas = [cv2.contourArea(c) for c in contours]
            click.echo(f"\nStatistics:")
            click.echo(f"  Min area: {min(areas):.0f} pixels")
            click.echo(f"  Max area: {max(areas):.0f} pixels")
            click.echo(f"  Avg area: {sum(areas) / len(areas):.0f} pixels")

    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option(
    "-o",
    "--output",
    type=click.Path(),
    required=True,
    help="Output SVG file path",
)
@click.option(
    "--use-potrace",
    is_flag=True,
    default=True,
    help="Use potrace for vectorization (default: True)",
)
def vectorize(input_path: str, output: str, use_potrace: bool) -> None:
    """Vectorize a binary image to SVG."""
    click.echo(f"Vectorizing: {input_path}")

    # Check if potrace is available
    if use_potrace:
        vectorizer = Vectorizer()
        if not vectorizer.is_potrace_available():
            click.echo(
                "⚠ Warning: pypotrace not installed. Using fallback method.",
                err=True,
            )
            click.echo("  Install with: pip install pypotrace", err=True)
            use_potrace = False

    try:
        # Load image
        loader = ImageLoader()
        image = loader.load(input_path)

        # Vectorize
        click.echo("  Vectorizing...")
        vectorizer = Vectorizer()
        svg_data = vectorizer.vectorize(image, use_potrace=use_potrace)

        # Save
        exporter = Exporter()
        exporter.save_svg(svg_data, output)

        click.echo(f"✓ Done! Saved to {output}")

    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
def info() -> None:
    """Show system information and check dependencies."""
    click.echo("Wokflower v0.1.0")
    click.echo("\nDependency Status:")

    # Check OpenCV
    try:
        import cv2

        click.echo(f"  ✓ OpenCV: {cv2.__version__}")
    except ImportError:
        click.echo("  ✗ OpenCV: Not installed")

    # Check NumPy
    try:
        import numpy

        click.echo(f"  ✓ NumPy: {numpy.__version__}")
    except ImportError:
        click.echo("  ✗ NumPy: Not installed")

    # Check pypotrace
    vectorizer = Vectorizer()
    if vectorizer.is_potrace_available():
        click.echo("  ✓ pypotrace: Available")
    else:
        click.echo("  ✗ pypotrace: Not installed (optional)")
        click.echo("    Install with: pip install pypotrace")

    # Check Pillow
    try:
        import PIL

        click.echo(f"  ✓ Pillow: {PIL.__version__}")
    except ImportError:
        click.echo("  ✗ Pillow: Not installed")

    # Check svgwrite
    try:
        import svgwrite

        click.echo(f"  ✓ svgwrite: {svgwrite.__version__}")
    except ImportError:
        click.echo("  ✗ svgwrite: Not installed")


def main() -> int:
    """Main entry point."""
    cli()
    return 0


if __name__ == "__main__":
    sys.exit(main())
