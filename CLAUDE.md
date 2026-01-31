# CLAUDE.md - AI Assistant Guide for Wokflower

This document serves as a comprehensive guide for AI assistants (like Claude) working with the Wokflower codebase. It outlines the project structure, development workflows, coding conventions, and best practices.

## Document Status

**Last Updated:** 2026-01-31
**Repository Status:** Active Development
**Project Stage:** Feature Complete (Phases A-D)

> **Note:** This document is actively maintained. AI assistants should update this file whenever significant changes are made to the project structure or workflows.

---

## Project Overview

### Purpose

**Wokflower** is an image processing application designed to help users create high-quality decals/stickers for printing. The application takes raster images and processes them to produce clean, printable output suitable for vinyl cutting, screen printing, or digital printing.

**Key Use Cases:**
- Converting logos and graphics to vector format for scaling without quality loss
- Isolating design elements (lettering, lines, logos) from complex images
- Separating image layers by color or contour for multi-layer printing
- Preparing artwork for vinyl cutters, screen printing, and other reproduction methods
- Automatic region detection for logos, text, and shapes
- Logo bank management with matching and replacement

### Technology Stack

**Language:** Python 3.10+

**Core Libraries:**
- **OpenCV (cv2)** - Image processing, contour detection, edge detection
- **NumPy** - Array operations and numerical processing
- **Pillow (PIL)** - Image file I/O and basic manipulation
- **pypotrace** - Raster to vector conversion (bitmap tracing)
- **svgwrite** - SVG file generation and manipulation
- **CairoSVG** - SVG to PNG rendering
- **Click** - CLI framework

**Desktop GUI:**
- **PySide6** - Qt-based desktop GUI with visual editing

**Testing:**
- **pytest** - Unit and integration testing
- **pytest-cov** - Code coverage reporting

**Development Tools:**
- **Black** - Code formatting (line-length: 88)
- **Flake8** - Linting
- **mypy** - Type checking

---

## Repository Structure

```
wokflower/
├── .gitignore                  # Git ignore patterns
├── CLAUDE.md                   # This file - AI assistant guide
├── README.md                   # Project documentation and usage guide
├── requirements.txt            # Python dependencies
├── requirements-dev.txt        # Development dependencies
├── setup.py                    # Package installation configuration
├── pyproject.toml              # Python project configuration (Black, mypy, pytest)
├── run_gui.py                  # GUI launcher script
│
├── wokflower/                  # Main package directory
│   ├── __init__.py            # Package initialization with exports
│   ├── __main__.py            # CLI entry point
│   │
│   ├── core/                  # Core processing modules
│   │   ├── __init__.py
│   │   ├── image_loader.py    # Image loading and validation
│   │   ├── contour_detector.py # Contour detection algorithms
│   │   ├── vectorizer.py      # Raster to vector conversion
│   │   ├── layer_separator.py # Layer separation by color/contour
│   │   └── exporter.py        # SVG/PNG export functionality
│   │
│   ├── regions/               # Region detection modules
│   │   ├── __init__.py
│   │   ├── region_detector.py  # Automatic ROI detection (logos, text, shapes)
│   │   ├── region_classifier.py # ML-based region classification
│   │   ├── region_selector.py  # Region filtering and selection
│   │   ├── region_extractor.py # Region extraction and saving
│   │   └── bbox_manager.py     # Bounding box operations and NMS
│   │
│   ├── logo/                  # Logo bank modules
│   │   ├── __init__.py
│   │   ├── logo_bank.py       # Logo library management
│   │   ├── logo_matcher.py    # Multi-algorithm logo matching
│   │   └── logo_replacer.py   # Logo replacement with blending
│   │
│   ├── gui/                   # Desktop GUI modules (PySide6)
│   │   ├── __init__.py
│   │   ├── main_window.py     # Main application window
│   │   ├── image_viewer.py    # Interactive image viewer with zoom/pan
│   │   ├── processing_panel.py # Processing controls panel
│   │   ├── region_panel.py    # Region detection panel
│   │   └── logo_panel.py      # Logo bank browser panel
│   │
│   ├── utils/                 # Utility functions
│   │   ├── __init__.py
│   │   ├── color_utils.py     # Color manipulation and analysis
│   │   ├── preprocessing.py   # Image preprocessing utilities
│   │   └── validators.py      # Input validation
│   │
│   └── cli/                   # CLI interface
│       ├── __init__.py
│       └── commands.py        # All CLI command definitions
│
├── tests/                     # Test files (~605 lines)
│   ├── __init__.py
│   ├── test_image_loader.py
│   ├── test_contour_detector.py
│   ├── test_vectorizer.py
│   ├── test_layer_separator.py
│   ├── test_exporter.py
│   ├── test_region_detector.py
│   └── test_logo_bank.py
│
├── logo_bank/                 # Logo library storage
│   ├── README.md
│   ├── brands/                # Brand logos
│   ├── custom/                # User custom logos
│   └── templates/             # Design templates
│
└── examples/                  # Example images and outputs
    └── output/                # Example processed outputs
```

---

## Key Classes and APIs

### Core Module (`wokflower/core/`)

| Class | File | Purpose |
|-------|------|---------|
| `ImageLoader` | `image_loader.py:9` | Load and validate images with optional size limits |
| `ContourDetector` | `contour_detector.py` | Detect contours with threshold and area filtering |
| `Vectorizer` | `vectorizer.py` | Convert raster to vector using pypotrace |
| `LayerSeparator` | `layer_separator.py` | Separate image layers by color or contour |
| `Exporter` | `exporter.py` | Export to SVG/PNG formats |

### Region Module (`wokflower/regions/`)

| Class | File | Purpose |
|-------|------|---------|
| `RegionDetector` | `region_detector.py:48` | Detect logos, text, and shapes automatically |
| `Region` | `region_detector.py:21` | Dataclass representing a detected region |
| `RegionType` | `region_detector.py:9` | Enum: UNKNOWN, LOGO, TEXT, SHAPE, IMAGE, BACKGROUND |
| `RegionClassifier` | `region_classifier.py` | Classify regions using ML features |
| `RegionSelector` | `region_selector.py` | Filter regions by type, size, confidence |
| `BoundingBoxManager` | `bbox_manager.py` | Bounding box operations and NMS |

### Logo Module (`wokflower/logo/`)

| Class | File | Purpose |
|-------|------|---------|
| `LogoBank` | `logo_bank.py:49` | Manage logo library with categories and tags |
| `LogoEntry` | `logo_bank.py:13` | Dataclass for logo metadata |
| `LogoMatcher` | `logo_matcher.py` | Multi-algorithm matching (ORB, template, histogram) |
| `MatchResult` | `logo_matcher.py` | Dataclass for match results |
| `LogoReplacer` | `logo_replacer.py` | Replace detected logos with clean versions |

### GUI Module (`wokflower/gui/`)

| Class | File | Purpose |
|-------|------|---------|
| `MainWindow` | `main_window.py:29` | Main application window with tabs |
| `ImageViewer` | `image_viewer.py` | Interactive viewer with zoom/pan |
| `ProcessingPanel` | `processing_panel.py` | Vectorize, contours, layers controls |
| `RegionPanel` | `region_panel.py` | Region detection with live preview |
| `LogoPanel` | `logo_panel.py` | Logo bank browser and matching |

---

## CLI Commands Reference

### Basic Processing

```bash
# Process image to SVG
wokflower process input.png -o output.svg --threshold 127

# Detect contours
wokflower detect input.png --threshold 127 --min-area 100

# Vectorize to SVG
wokflower vectorize input.png -o output.svg

# Separate into color layers
wokflower separate input.png -o layers/ --num-colors 3 --format svg
```

### Region Detection

```bash
# Detect all regions
wokflower detect-regions input.png -o regions/ --detect-type all

# Detect only logos
wokflower detect-regions input.png -o regions/ --detect-type logos

# Highlight regions on image
wokflower highlight-regions input.png -o annotated.png

# List regions with details
wokflower list-regions input.png --type logo --min-area 1000
```

### Logo Bank

```bash
# Add logo to bank
wokflower logo-bank add logo.png --name "Nike" --category brands --tags "sports,shoes"

# List all logos
wokflower logo-bank list --category brands

# Show statistics
wokflower logo-bank stats

# Replace logos in image
wokflower replace-logos input.png output.png --min-confidence 0.5

# Match a logo
wokflower match-logo input.png --top-k 3
```

### Other Commands

```bash
# Launch GUI
wokflower gui

# Show dependency info
wokflower info
```

---

## Development Workflows

### Branch Strategy

#### Branching Convention
- `main` or `master`: Production-ready code
- `develop`: Integration branch for features
- `feature/*`: New features
- `bugfix/*`: Bug fixes
- `hotfix/*`: Urgent production fixes
- `claude/*`: AI assistant working branches

#### Workflow for AI Assistants
1. **Always work on designated branch** - Do not switch branches without explicit permission
2. **Make atomic commits** - Each commit should represent a logical unit of work
3. **Write clear commit messages** - Follow conventional commit format
4. **Push regularly** - Push completed work to remote to ensure it's backed up

### Git Operations

#### Committing Changes
```bash
# Stage specific files
git add <file1> <file2>

# Commit with descriptive message
git commit -m "type(scope): description"

# Commit types: feat, fix, docs, style, refactor, test, chore
```

#### Pushing Changes
```bash
# Always use -u flag for new branches
git push -u origin <branch-name>

# For subsequent pushes
git push origin <branch-name>
```

#### Network Retry Policy
- If push/fetch/pull fails due to network errors, retry up to 4 times
- Use exponential backoff: 2s, 4s, 8s, 16s between retries

---

## Coding Conventions

### General Principles

1. **Keep It Simple** - Avoid over-engineering; implement only what's needed
2. **No Premature Abstraction** - Don't create utilities for one-time operations
3. **Self-Documenting Code** - Use clear variable and function names
4. **Comments for Complexity** - Add comments only where logic isn't self-evident
5. **Security First** - Always consider OWASP Top 10 vulnerabilities

### Code Style

**Python Style Guide:** PEP 8 compliance enforced by Black and Flake8

**Key Points:**
- **Indentation:** 4 spaces (no tabs)
- **Line Length:** 88 characters (Black default)
- **Imports:** Grouped and sorted (stdlib, third-party, local)
- **Type Hints:** Required for all function signatures
- **Docstrings:** Required for all public functions, classes, and modules (Google style)

### Naming Conventions

- **Functions:** `snake_case` with verbs (e.g., `load_image`, `detect_contours`)
- **Variables:** `snake_case` with nouns (e.g., `image_data`, `contour_list`)
- **Constants:** `UPPER_SNAKE_CASE` (e.g., `MAX_IMAGE_SIZE`, `SUPPORTED_FORMATS`)
- **Classes:** `PascalCase` (e.g., `ImageLoader`, `RegionDetector`)
- **Private members:** Prefix with single underscore (e.g., `_process_internal`)
- **Boolean variables:** Start with `is_`, `has_`, `can_` (e.g., `is_valid`, `has_alpha`)

---

## Testing Strategy

### Test Structure

**Framework:** pytest with pytest-cov for coverage

**Test Files:**
- `test_image_loader.py` - Image loading and validation
- `test_contour_detector.py` - Contour detection algorithms
- `test_vectorizer.py` - Raster to vector conversion
- `test_layer_separator.py` - Layer separation
- `test_exporter.py` - Export functionality
- `test_region_detector.py` - Region detection
- `test_logo_bank.py` - Logo bank management

**Test Coverage Target:** Minimum 80% code coverage

### Running Tests

```bash
# Run all tests (configured in pyproject.toml)
pytest

# Run with coverage report
pytest --cov=wokflower --cov-report=html

# Run specific test file
pytest tests/test_region_detector.py

# Run with verbose output
pytest -v

# Run tests matching a pattern
pytest -k "logo"
```

---

## Dependencies

### Production (requirements.txt)

```
opencv-python>=4.8.0      # Image processing and contour detection
numpy>=1.24.0             # Numerical operations
Pillow>=10.0.0            # Image I/O and manipulation
pypotrace>=0.2.0          # Raster to vector conversion
svgwrite>=1.4.3           # SVG generation
cairosvg>=2.7.0           # SVG to PNG rendering
click>=8.1.0              # CLI framework
PySide6>=6.6.0            # Desktop GUI framework
```

### Development (requirements-dev.txt)

```
pytest>=7.4.0             # Testing framework
pytest-cov>=4.1.0         # Coverage reporting
black>=23.7.0             # Code formatting
flake8>=6.1.0             # Linting
mypy>=1.5.0               # Type checking
```

### System Dependencies

- Python 3.10 or higher
- potrace (system binary) - Install via package manager
  - Ubuntu/Debian: `sudo apt-get install potrace`
  - macOS: `brew install potrace`
  - Windows: Download from potrace.sourceforge.net

---

## Configuration Files

### pyproject.toml

```toml
[tool.black]
line-length = 88
target-version = ['py310', 'py311', 'py312']

[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
ignore_missing_imports = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --cov=wokflower --cov-report=html --cov-report=term"
```

---

## AI Assistant Guidelines

### Always Do:
1. Read files before modifying them
2. Use TodoWrite tool for complex, multi-step tasks
3. Make atomic commits with clear messages
4. Update CLAUDE.md when making structural changes
5. Write secure code (check for OWASP vulnerabilities)
6. Keep solutions simple and focused
7. Test changes when possible
8. Ask for clarification when requirements are ambiguous

### Never Do:
1. Modify code without reading it first
2. Push to main/master without explicit permission
3. Add features beyond what was requested
4. Commit secrets or sensitive data
5. Create premature abstractions
6. Add unnecessary comments or docstrings
7. Switch branches without permission
8. Skip hooks or use --no-verify

### Code References

When referencing code, use the format: `file_path:line_number`

Example: "The region detection logic is in `wokflower/regions/region_detector.py:77`"

---

## Project-Specific Notes

### Image Processing Pipeline

**Standard Processing Flow:**
1. **Load Image** - Validate format, size, color space (`ImageLoader.load()`)
2. **Preprocess** - Resize if needed, enhance contrast, denoise (`ImagePreprocessor`)
3. **Detect Contours** - Apply edge detection, find contours, filter noise (`ContourDetector.detect()`)
4. **Separate Layers** - Group contours by color or hierarchy (`LayerSeparator`)
5. **Vectorize** - Convert raster contours to vector paths (`Vectorizer.vectorize()`)
6. **Export** - Generate SVG/PNG with proper scaling (`Exporter`)

### Region Detection Pipeline

**Region Detection Flow:**
1. **Edge Detection** - Canny edge detection with configurable thresholds
2. **Morphological Closing** - Connect edges to form regions
3. **Contour Finding** - Find external contours
4. **Property Calculation** - Area, aspect ratio, extent, perimeter
5. **Classification** - Classify as logo, text, shape, or image
6. **Non-Max Suppression** - Remove overlapping detections

### Logo Matching Algorithms

The `LogoMatcher` class uses multiple algorithms for robust matching:
- **ORB Feature Matching** - Scale and rotation invariant
- **Template Matching** - Fast for exact matches
- **Histogram Comparison** - Color-based similarity

### Common Patterns

**Error Handling:**
```python
def load_image(path: str) -> np.ndarray:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Image not found: {path}")
    image = cv2.imread(path)
    if image is None:
        raise ValueError(f"Unable to read image: {path}")
    return image
```

**Dataclasses for Configuration:**
```python
@dataclass
class Region:
    bbox: Tuple[int, int, int, int]
    region_type: RegionType = RegionType.UNKNOWN
    confidence: float = 0.0
    area: int = 0
    properties: Dict = None
```

### Gotchas and Known Issues

**OpenCV Color Spaces:**
- OpenCV uses BGR by default, not RGB
- Convert when interfacing with other libraries: `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)`

**Contour Detection:**
- Very small contours are often noise - filter by `min_area`
- Contour hierarchy is important for nested shapes (letters with holes)
- Different threshold values dramatically affect results

**Potrace:**
- Requires binary (black/white) input images
- Works best with clean, high-contrast images
- May need preprocessing (thresholding, morphological operations)

**PySide6 GUI:**
- Run event loop with `app.exec()` not `app.exec_()`
- Use `QSettings` for persistent window state
- Connect signals after widget creation

---

## Roadmap Status

### Phase A - Core Functionality - COMPLETE
- Project setup and structure
- Image loading and validation
- Contour detection with OpenCV
- Raster to vector conversion (pypotrace)
- Layer separation (color, contour, hue)
- SVG/PNG export
- CLI interface with Click
- Image preprocessing utilities

### Phase B - Region Detection - COMPLETE
- Automatic region detection (logos, text, shapes)
- Region classification with ML features
- Bounding box management and NMS
- Region extraction and isolation
- Flexible region selection system

### Phase C - Logo Bank - COMPLETE
- Logo library management with categories
- Multi-algorithm matching (ORB, template, histogram)
- Automatic logo replacement with blending
- Search and statistics
- JSON-based indexing

### Phase D - Desktop GUI - COMPLETE
- PySide6-based desktop application
- Interactive image viewer with zoom/pan
- Processing panel (vectorize, layers, contours)
- Region detection panel with live preview
- Logo bank browser and matching interface
- Real-time visual feedback

### Phase E - Future Enhancements - PLANNED
- Automatic logo download from seeklogo.com
- Logo search by theme or brand
- Web interface (Flask + React)
- Batch processing with queue
- Plugin system for extensions

---

## Changelog

### 2026-01-31
- Updated CLAUDE.md to reflect current repository state
- Documented all implemented modules (core, regions, logo, gui)
- Added CLI command reference
- Added key classes and APIs table
- Updated dependencies to include PySide6
- Documented region detection and logo matching pipelines

### 2025-12-22
- Updated with full Wokflower project specifications
- Added Python technology stack details
- Documented complete project structure
- Added dependencies and configuration information

### 2025-12-02
- Initial CLAUDE.md creation
- Repository initialized

---

**Remember:** This is a living document. Keep it updated as the project evolves. Future AI assistants working on this codebase will rely on this information to work effectively and follow established patterns.
