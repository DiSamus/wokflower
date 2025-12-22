# 🌸 Wokflower

**Image processing tool for creating high-quality decals and stickers**

Wokflower helps you transform raster images into clean, print-ready artwork suitable for vinyl cutting, screen printing, and digital printing. Isolate design elements, convert to vectors, and export in multiple formats.

---

## ✨ Features

- **🔍 Automatic Contour Detection** - Intelligently detect edges and shapes in images
- **🎨 Raster to Vector Conversion** - Convert bitmap images to scalable SVG format
- **📐 Layer Separation** - Separate elements by color, contour, or hierarchy
- **💾 Multi-Format Export** - Export to SVG (vector) and PNG (raster) formats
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
│   ├── utils/          # Utility functions
│   └── cli/            # CLI interface
├── tests/              # Test suite
├── examples/           # Example images
├── docs/               # Documentation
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

---

## 📞 Support

- **Issues:** [GitHub Issues](https://github.com/DiSamus/wokflower/issues)
- **Discussions:** [GitHub Discussions](https://github.com/DiSamus/wokflower/discussions)

---

## 🗺️ Roadmap

### Phase 1 - Core Functionality (Current)
- ✅ Project setup and structure
- ⏳ Image loading and validation
- ⏳ Contour detection
- ⏳ Vectorization
- ⏳ Layer separation
- ⏳ SVG/PNG export
- ⏳ CLI interface

### Phase 2 - Enhanced Features
- 🔜 GUI interface (PyQt5)
- 🔜 Advanced color separation
- 🔜 Batch processing
- 🔜 Image preprocessing tools
- 🔜 Template library

### Phase 3 - Professional Tools
- 🔜 Web interface
- 🔜 Cloud processing
- 🔜 Integration with design tools
- 🔜 Plugin system

---

**Made for creators, designers, and print enthusiasts** 🎨✨
