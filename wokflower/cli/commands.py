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


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option(
    "-o",
    "--output-dir",
    type=click.Path(),
    default="regions",
    help="Output directory for regions",
)
@click.option(
    "--detect-type",
    type=click.Choice(["all", "logos", "text", "shapes"]),
    default="all",
    help="Type of regions to detect",
)
@click.option(
    "--min-size",
    type=int,
    default=500,
    help="Minimum region size in pixels",
)
@click.option(
    "--save-preview",
    is_flag=True,
    help="Save preview image with highlighted regions",
)
def detect_regions(
    input_path: str,
    output_dir: str,
    detect_type: str,
    min_size: int,
    save_preview: bool,
) -> None:
    """Detect and extract regions of interest (logos, text, shapes)."""
    click.echo(f"Detecting regions in: {input_path}")

    try:
        from wokflower.regions import RegionDetector
        from wokflower.regions.region_extractor import RegionExtractor

        # Load image
        loader = ImageLoader()
        image = loader.load(input_path)

        # Detect regions
        detector = RegionDetector(min_region_size=min_size)

        if detect_type == "logos":
            regions = detector.detect_logos(image)
            click.echo(f"  Found {len(regions)} logo regions")
        elif detect_type == "text":
            regions = detector.detect_text_regions(image)
            click.echo(f"  Found {len(regions)} text regions")
        elif detect_type == "shapes":
            regions = detector.detect_shapes(image)
            click.echo(f"  Found {len(regions)} shape regions")
        else:
            regions = detector.detect_all_regions(image)
            click.echo(f"  Found {len(regions)} total regions")

        if not regions:
            click.echo("  No regions detected.")
            return

        # Show region summary
        click.echo("\nRegion Summary:")
        for i, region in enumerate(regions):
            region_type = (
                region.region_type.value
                if hasattr(region.region_type, "value")
                else "unknown"
            )
            click.echo(
                f"  Region {i + 1}: {region_type} "
                f"(area: {region.area}, confidence: {region.confidence:.2f})"
            )

        # Save regions
        click.echo(f"\nSaving regions to: {output_dir}/")
        saved_paths = RegionExtractor.save_regions(
            image, regions, output_dir
        )
        click.echo(f"  Saved {len(saved_paths)} regions")

        # Save preview if requested
        if save_preview:
            preview = RegionExtractor.create_region_preview(image, regions)
            preview_path = os.path.join(output_dir, "preview.png")
            exporter = Exporter()
            exporter.save_png(preview, preview_path)
            click.echo(f"  Saved preview to: {preview_path}")

        click.echo(f"\n✓ Done!")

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
    help="Output image path with highlighted regions",
)
@click.option(
    "--region-type",
    type=click.Choice(["all", "logo", "text", "shape", "image"]),
    default="all",
    help="Only highlight this region type",
)
def highlight_regions(
    input_path: str, output: str, region_type: str
) -> None:
    """Highlight detected regions in image."""
    click.echo(f"Highlighting regions in: {input_path}")

    try:
        from wokflower.regions import RegionDetector
        from wokflower.regions.region_extractor import RegionExtractor

        # Load image
        loader = ImageLoader()
        image = loader.load(input_path)

        # Detect regions
        detector = RegionDetector()
        regions = detector.detect_all_regions(image)

        click.echo(f"  Detected {len(regions)} regions")

        # Create preview
        highlight_type = None if region_type == "all" else region_type
        preview = RegionExtractor.create_region_preview(
            image, regions, highlight_type=highlight_type
        )

        # Save
        exporter = Exporter()
        exporter.save_png(preview, output)

        click.echo(f"✓ Saved to: {output}")

    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option(
    "--type",
    "region_type",
    type=click.Choice(["logo", "text", "shape"]),
    help="Filter by region type",
)
@click.option(
    "--min-area",
    type=int,
    help="Minimum area in pixels",
)
@click.option(
    "--max-area",
    type=int,
    help="Maximum area in pixels",
)
def list_regions(
    input_path: str,
    region_type: Optional[str],
    min_area: Optional[int],
    max_area: Optional[int],
) -> None:
    """List all detected regions with details."""
    click.echo(f"Analyzing regions in: {input_path}")

    try:
        from wokflower.regions import RegionDetector, RegionSelector, RegionType

        # Load image
        loader = ImageLoader()
        image = loader.load(input_path)

        # Detect regions
        detector = RegionDetector()
        regions = detector.detect_all_regions(image)

        # Apply filters
        selector = RegionSelector()

        if region_type:
            region_enum = RegionType(region_type)
            regions = selector.select_by_type(regions, region_enum)

        if min_area or max_area:
            regions = selector.select_by_size(
                regions,
                min_area=min_area or 0,
                max_area=max_area or float("inf"),
            )

        # Display results
        click.echo(f"\nFound {len(regions)} matching regions:\n")

        for i, region in enumerate(regions):
            x, y, w, h = region.bbox
            region_type_str = (
                region.region_type.value
                if hasattr(region.region_type, "value")
                else "unknown"
            )

            click.echo(f"Region {i + 1}:")
            click.echo(f"  Type: {region_type_str}")
            click.echo(f"  BBox: ({x}, {y}, {w}, {h})")
            click.echo(f"  Area: {region.area} pixels")
            click.echo(f"  Confidence: {region.confidence:.2f}")
            click.echo(
                f"  Aspect Ratio: {region.properties.get('aspect_ratio', 0):.2f}"
            )
            click.echo("")

    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.group()
def logo_bank() -> None:
    """Manage logo bank (add, remove, search logos)."""
    pass


@logo_bank.command()
@click.argument("logo_path", type=click.Path(exists=True))
@click.option("--name", required=True, help="Logo name/identifier")
@click.option(
    "--category",
    type=click.Choice(["brands", "custom", "templates"]),
    default="custom",
    help="Logo category",
)
@click.option("--tags", help="Comma-separated tags")
@click.option("--description", default="", help="Logo description")
def add(logo_path: str, name: str, category: str, tags: str, description: str) -> None:
    """Add a logo to the bank."""
    try:
        from wokflower.logo import LogoBank

        bank = LogoBank()

        # Parse tags
        tag_list = [t.strip() for t in tags.split(",")] if tags else []

        # Add logo
        entry = bank.add_logo(
            logo_path=logo_path,
            name=name,
            category=category,
            tags=tag_list,
            description=description,
        )

        click.echo(f"✓ Added logo '{name}' to bank")
        click.echo(f"  Category: {entry.category}")
        click.echo(f"  Path: {entry.path}")
        if entry.tags:
            click.echo(f"  Tags: {', '.join(entry.tags)}")

    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@logo_bank.command()
@click.option("--query", default="", help="Search query")
@click.option(
    "--category",
    type=click.Choice(["brands", "custom", "templates"]),
    help="Filter by category",
)
@click.option("--tags", help="Filter by tags (comma-separated)")
def list(query: str, category: str, tags: str) -> None:
    """List logos in the bank."""
    try:
        from wokflower.logo import LogoBank

        bank = LogoBank()

        # Parse tags
        tag_list = [t.strip() for t in tags.split(",")] if tags else None

        # Search
        logos = bank.search_logos(query=query, category=category, tags=tag_list)

        if not logos:
            click.echo("No logos found.")
            return

        click.echo(f"\nFound {len(logos)} logo(s):\n")

        for logo in logos:
            click.echo(f"  {logo.name}")
            click.echo(f"    Category: {logo.category}")
            click.echo(f"    Path: {logo.path}")
            if logo.description:
                click.echo(f"    Description: {logo.description}")
            if logo.tags:
                click.echo(f"    Tags: {', '.join(logo.tags)}")
            if logo.metadata:
                if "width" in logo.metadata and "height" in logo.metadata:
                    click.echo(
                        f"    Size: {logo.metadata['width']}x{logo.metadata['height']}"
                    )
            click.echo("")

    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@logo_bank.command()
def stats() -> None:
    """Show logo bank statistics."""
    try:
        from wokflower.logo import LogoBank

        bank = LogoBank()
        stats = bank.get_statistics()

        click.echo("\nLogo Bank Statistics:")
        click.echo(f"  Total logos: {stats['total_logos']}")
        click.echo("\n  By category:")
        for category, count in stats["by_category"].items():
            click.echo(f"    {category}: {count}")
        click.echo(f"\n  Total tags: {stats['total_tags']}")
        click.echo(f"  Unique tags: {stats['unique_tags']}")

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
    help="Output image path",
)
@click.option(
    "--min-confidence",
    type=float,
    default=0.5,
    help="Minimum confidence for replacement",
)
def replace_logos(input_path: str, output: str, min_confidence: float) -> None:
    """Detect logos and replace with clean versions from bank."""
    click.echo(f"Processing: {input_path}")

    try:
        from wokflower.logo import LogoBank, LogoMatcher, LogoReplacer
        from wokflower.regions import RegionDetector

        # Load image
        loader = ImageLoader()
        image = loader.load(input_path)

        # Detect logo regions
        click.echo("  Detecting logo regions...")
        detector = RegionDetector()
        logos = detector.detect_logos(image)
        click.echo(f"  Found {len(logos)} potential logos")

        if not logos:
            click.echo("  No logos detected. Saving original.")
            exporter = Exporter()
            exporter.save_png(image, output)
            return

        # Initialize logo bank and replacer
        bank = LogoBank()
        matcher = LogoMatcher(bank)
        replacer = LogoReplacer(bank, matcher)

        # Replace logos
        click.echo("  Matching and replacing logos...")
        result, matches = replacer.replace_multiple(
            image, logos, min_confidence=min_confidence
        )

        click.echo(f"  Replaced {len(matches)} logo(s):")
        for region, match in matches:
            click.echo(
                f"    - {match.logo_entry.name} "
                f"(confidence: {match.confidence:.2f})"
            )

        # Save result
        exporter = Exporter()
        exporter.save_png(result, output)

        click.echo(f"\n✓ Saved to: {output}")

    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("input_path", type=click.Path(exists=True))
@click.option("--top-k", type=int, default=3, help="Number of matches to show")
def match_logo(input_path: str, top_k: int) -> None:
    """Find matching logos in bank for an image."""
    click.echo(f"Searching for matches: {input_path}")

    try:
        from wokflower.logo import LogoBank, LogoMatcher

        # Load image
        loader = ImageLoader()
        image = loader.load(input_path)

        # Initialize matcher
        bank = LogoBank()
        matcher = LogoMatcher(bank)

        # Find matches
        matches = matcher.find_matches(image, top_k=top_k)

        if not matches:
            click.echo("  No matches found in logo bank.")
            return

        click.echo(f"\nTop {len(matches)} matches:\n")

        for i, match in enumerate(matches, 1):
            click.echo(f"{i}. {match.logo_entry.name}")
            click.echo(f"   Similarity: {match.similarity_score:.2f}")
            click.echo(f"   Confidence: {match.confidence:.2f}")
            click.echo(f"   Category: {match.logo_entry.category}")
            click.echo("")

    except Exception as e:
        click.echo(f"✗ Error: {e}", err=True)
        sys.exit(1)


@cli.command()
def gui() -> None:
    """Launch graphical user interface."""
    try:
        from wokflower.gui.main_window import main as gui_main

        click.echo("🚀 Launching Wokflower GUI...")
        gui_main()

    except ImportError as e:
        click.echo(
            "✗ GUI dependencies not installed. Install with: pip install PySide6",
            err=True,
        )
        sys.exit(1)
    except Exception as e:
        click.echo(f"✗ Error launching GUI: {e}", err=True)
        sys.exit(1)


def main() -> int:
    """Main entry point."""
    cli()
    return 0


if __name__ == "__main__":
    sys.exit(main())
