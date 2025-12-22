# 🌸 Wokflower

**Image processing tool for creating high-quality decals and stickers**

Wokflower helps you transform raster images into clean, print-ready artwork suitable for vinyl cutting, screen printing, and digital printing. Isolate design elements, convert to vectors, and export in multiple formats.

---

## ✨ Features

- **🔍 Automatic Contour Detection** - Intelligently detect edges and shapes in images
- **🎨 Raster to Vector Conversion** - Convert bitmap images to scalable SVG format
- **📐 Layer Separation** - Separate elements by color, contour, or hierarchy
- **🎯 Region Detection & Extraction** - Automatically find and isolate logos, text, and shapes
- **🏦 Logo Bank & Matching** - Store clean logos and auto-replace detected instances
- **💾 Multi-Format Export** - Export to SVG (vector) and PNG (raster) formats
- **🖥️ Desktop GUI** - User-friendly graphical interface with live preview
- **⚡ Batch Processing** - Process multiple images efficiently
- **🎯 Print-Ready Output** - Optimized for vinyl cutters and printing

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.10 or higher**
- **potrace** (system binary for vectorization)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/DiSamus/wokflower.git
   cd wokflower
   ```

2. **Install potrace:**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install potrace

   # macOS
   brew install potrace

   # Windows
   # Download from http://potrace.sourceforge.net/
   ```

3. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install Wokflower:**
   ```bash
   pip install -e .
   # For development
   pip install -e ".[dev]"
   ```

---

## 📖 Usage

### Graphical User Interface (Recommended)

**Launch the GUI:**
```bash
# Method 1: Via CLI command
wokflower gui

# Method 2: Direct launcher
python run_gui.py

# Method 3: As module
python -m wokflower.gui.main_window
```

**GUI Features:**
- **Visual Workflow** - Drag & drop images, see results instantly
- **Processing Panel** - Vectorize, detect contours, separate layers
- **Region Detection** - Find and extract logos, text, shapes
- **Logo Bank** - Manage logo library, match and replace logos
- **Interactive Viewer** - Zoom, pan, click to select regions
- **Live Preview** - See changes in real-time

### Command Line Interface

**Basic usage:**
```bash
# Process an image with default settings
wokflower process input.png -o output.svg

# Detect contours and preview
wokflower detect input.png --preview

# Separate layers by color
wokflower separate input.png --by-color -o layers/

# Convert to vector with custom threshold
wokflower vectorize input.png --threshold 128 -o output.svg

# Export to multiple formats
wokflower export input.png -o output.svg output.png
```

**Region Detection:**
```bash
# Detect all regions
wokflower detect-regions input.png -o regions/

# Detect only logos
wokflower detect-regions input.png --type logos

# Highlight regions on image
wokflower highlight-regions input.png -o annotated.png
```

**Logo Bank Operations:**
```bash
# Add logo to bank
wokflower logo-bank add logo.png --name "Nike" --category brands

# List all logos
wokflower logo-bank list

# Search logos
wokflower logo-bank list --category brands --search nike

# Get statistics
wokflower logo-bank stats

# Replace logos in image
wokflower replace-logos input.png output.png --threshold 0.7

# Match a specific logo
wokflower match-logo input.png "Nike"
```

### Python API

```python
from wokflower import ImageLoader, ContourDetector, Vectorizer, Exporter

# Load an image
loader = ImageLoader()
image = loader.load("path/to/image.png")

# Detect contours
detector = ContourDetector(threshold=127, min_area=100)
contours = detector.detect(image)

# Vectorize
vectorizer = Vectorizer()
svg_data = vectorizer.vectorize(contours)

# Export
exporter = Exporter()
exporter.save_svg(svg_data, "output.svg")
exporter.save_png(svg_data, "output.png", width=1000)
```

---

## 🎯 Use Cases

### Creating Vinyl Decals
```bash
# Process a logo for vinyl cutting
wokflower process logo.png \
  --threshold 150 \
  --simplify \
  --min-area 200 \
  -o decal.svg
```

### Multi-Layer Screen Printing
```bash
# Separate colors for screen printing
wokflower separate design.png \
  --by-color \
  --num-colors 3 \
  -o layers/color_{n}.svg
```

### Logo Cleanup
```bash
# Extract and clean up a logo
wokflower process photo_with_logo.jpg \
  --crop auto \
  --enhance-contrast \
  --vectorize \
  -o clean_logo.svg
```

---

## 🛠️ Development

### Setup Development Environment

```bash
# Install with development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run tests with coverage
pytest --cov=wokflower --cov-report=html

# Format code
black wokflower/ tests/

# Lint code
flake8 wokflower/ tests/

# Type check
mypy wokflower/
```

### Project Structure

```
wokflower/
├── wokflower/          # Main package
│   ├── core/           # Core processing modules
│   ├── regions/        # Region detection and classification
│   ├── logo/           # Logo bank and matching
│   ├── utils/          # Utility functions
│   ├── gui/            # Desktop GUI (PySide6)
│   └── cli/            # CLI interface
├── tests/              # Test suite
├── logo_bank/          # Logo library storage
│   ├── brands/         # Brand logos
│   ├── custom/         # User logos
│   └── templates/      # Design templates
├── examples/           # Example images
├── docs/               # Documentation
├── run_gui.py          # GUI launcher
└── scripts/            # Utility scripts
```

---

## 📚 Documentation

- **[CLAUDE.md](CLAUDE.md)** - Comprehensive guide for AI assistants
- **[Architecture](docs/architecture.md)** - System design and architecture (coming soon)
- **[Algorithms](docs/algorithms.md)** - Processing algorithms explained (coming soon)
- **[API Reference](docs/api.md)** - Full API documentation (coming soon)

---

## 🔧 Configuration

### Processing Parameters

Create a configuration file `.wokflower.json`:

```json
{
  "contour_detection": {
    "threshold": 127,
    "min_area": 100,
    "max_area": 100000,
    "blur_kernel": [5, 5]
  },
  "vectorization": {
    "turdsize": 2,
    "turnpolicy": "minority",
    "alphamax": 1.0,
    "opticurve": true,
    "opttolerance": 0.2
  },
  "export": {
    "svg_precision": 2,
    "png_dpi": 300
  }
}
```

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Guidelines

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests and linting
5. Commit your changes (`git commit -m 'feat: add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

See [CLAUDE.md](CLAUDE.md) for detailed development guidelines.

---

## 📝 License

[To be determined]

---

## 🙏 Acknowledgments

Built with:
- [OpenCV](https://opencv.org/) - Image processing
- [potrace](http://potrace.sourceforge.net/) - Bitmap tracing
- [NumPy](https://numpy.org/) - Numerical computing
- [Pillow](https://python-pillow.org/) - Image manipulation
- [svgwrite](https://github.com/mozman/svgwrite) - SVG generation
- [PySide6](https://www.qt.io/qt-for-python) - Desktop GUI framework
- [Click](https://click.palletsprojects.com/) - CLI framework

---

## 📞 Support

- **Issues:** [GitHub Issues](https://github.com/DiSamus/wokflower/issues)
- **Discussions:** [GitHub Discussions](https://github.com/DiSamus/wokflower/discussions)

---

## 🗺️ Roadmap

### Phase A - Core Functionality ✅ Complete
- ✅ Project setup and structure
- ✅ Image loading and validation
- ✅ Contour detection with OpenCV
- ✅ Raster to vector conversion (pypotrace)
- ✅ Layer separation (color, contour, hue)
- ✅ SVG/PNG export with multiple formats
- ✅ CLI interface with Click
- ✅ Image preprocessing utilities

### Phase B - Region Detection ✅ Complete
- ✅ Automatic region detection (logos, text, shapes)
- ✅ Region classification with ML features
- ✅ Bounding box management and NMS
- ✅ Region extraction and isolation
- ✅ Flexible region selection system

### Phase C - Logo Bank ✅ Complete
- ✅ Logo library management with categories
- ✅ Multi-algorithm matching (ORB, template, histogram)
- ✅ Automatic logo replacement with blending
- ✅ Search and statistics
- ✅ JSON-based indexing

### Phase D - Desktop GUI ✅ Complete
- ✅ PySide6-based desktop application
- ✅ Interactive image viewer with zoom/pan
- ✅ Processing panel (vectorize, layers, contours)
- ✅ Region detection panel with live preview
- ✅ Logo bank browser and matching interface
- ✅ Real-time visual feedback

### Phase E - Future Enhancements 🔜
- 🔜 Automatic logo download from seeklogo.com
- 🔜 Logo search by theme or brand
- 🔜 Web interface (Flask + React)
- 🔜 Batch processing with queue
- 🔜 Plugin system for extensions
- 🔜 Integration with design tools (Inkscape, GIMP)
- 🔜 Cloud processing and storage

---

**Made for creators, designers, and print enthusiasts** 🎨✨
