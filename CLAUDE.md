# CLAUDE.md - AI Assistant Guide for Wokflower

This document serves as a comprehensive guide for AI assistants (like Claude) working with the Wokflower codebase. It outlines the project structure, development workflows, coding conventions, and best practices.

## 📋 Document Status

**Last Updated:** 2025-12-22
**Repository Status:** Active Development
**Project Stage:** Initial Implementation

> 📌 **Note:** This document is actively maintained. AI assistants should update this file whenever significant changes are made to the project structure or workflows.

---

## 🎯 Project Overview

### Purpose

**Wokflower** is an image processing application designed to help users create high-quality decals/stickers for printing. The application takes raster images and processes them to produce clean, printable output suitable for vinyl cutting, screen printing, or digital printing.

**Key Use Cases:**
- Converting logos and graphics to vector format for scaling without quality loss
- Isolating design elements (lettering, lines, logos) from complex images
- Separating image layers by color or contour for multi-layer printing
- Preparing artwork for vinyl cutters, screen printing, and other reproduction methods

### Technology Stack

**Language:** Python 3.10+

**Core Libraries:**
- **OpenCV (cv2)** - Image processing, contour detection, edge detection
- **NumPy** - Array operations and numerical processing
- **Pillow (PIL)** - Image file I/O and basic manipulation
- **potrace** - Raster to vector conversion (bitmap tracing)
- **svgwrite** - SVG file generation and manipulation
- **CairoSVG** - SVG to PNG rendering

**Interface (Phase 1):**
- **CLI (Command Line Interface)** - Initial implementation for rapid development

**Future Enhancements:**
- **PyQt5/PySide6** - Desktop GUI for visual editing
- **Flask + React** - Web interface for browser-based processing

**Testing:**
- **pytest** - Unit and integration testing
- **pytest-cov** - Code coverage reporting

**Development Tools:**
- **Black** - Code formatting
- **Flake8** - Linting
- **mypy** - Type checking

---

## 📁 Repository Structure

```
wokflower/
├── .git/                       # Git repository data
├── .gitignore                  # Git ignore patterns
├── CLAUDE.md                   # This file - AI assistant guide
├── README.md                   # Project documentation and usage guide
├── requirements.txt            # Python dependencies
├── requirements-dev.txt        # Development dependencies
├── setup.py                    # Package installation configuration
├── pyproject.toml              # Python project configuration (Black, mypy)
│
├── wokflower/                  # Main package directory
│   ├── __init__.py            # Package initialization
│   ├── __main__.py            # CLI entry point
│   ├── core/                  # Core processing modules
│   │   ├── __init__.py
│   │   ├── image_loader.py    # Image loading and validation
│   │   ├── contour_detector.py # Contour detection algorithms
│   │   ├── vectorizer.py      # Raster to vector conversion
│   │   ├── layer_separator.py # Layer separation by color/contour
│   │   └── exporter.py        # SVG/PNG export functionality
│   ├── utils/                 # Utility functions
│   │   ├── __init__.py
│   │   ├── color_utils.py     # Color manipulation and analysis
│   │   ├── geometry_utils.py  # Geometric operations
│   │   └── validators.py      # Input validation
│   └── cli/                   # CLI interface
│       ├── __init__.py
│       └── commands.py        # Command definitions
│
├── tests/                     # Test files
│   ├── __init__.py
│   ├── test_image_loader.py
│   ├── test_contour_detector.py
│   ├── test_vectorizer.py
│   ├── test_layer_separator.py
│   ├── test_exporter.py
│   └── fixtures/              # Test images and data
│       └── sample_images/
│
├── examples/                  # Example images and outputs
│   ├── input/                 # Sample input images
│   └── output/                # Example processed outputs
│
├── docs/                      # Documentation
│   ├── architecture.md        # System architecture
│   ├── algorithms.md          # Processing algorithms explained
│   └── api.md                 # API documentation
│
└── scripts/                   # Utility scripts
    ├── install_potrace.sh     # Install potrace dependency
    └── benchmark.py           # Performance benchmarking
```

---

## 🚀 Development Workflows

### Branch Strategy

**Current Branch:** `claude/claude-md-mio89is3ugqp4uhx-01A9cjjHbPCj9dN6Dv18UQUr`

#### Branching Convention
- `main` or `master`: Production-ready code
- `develop`: Integration branch for features
- `feature/*`: New features
- `bugfix/*`: Bug fixes
- `hotfix/*`: Urgent production fixes
- `claude/*`: AI assistant working branches (like the current one)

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

## 💻 Coding Conventions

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

### File Naming

**Python Conventions:**
- Module files: `snake_case.py` (e.g., `image_loader.py`, `contour_detector.py`)
- Class files: `snake_case.py` containing `PascalCase` classes
- Test files: `test_<module_name>.py` (e.g., `test_image_loader.py`)
- Use descriptive names that reflect the file's purpose

### Function and Variable Naming

**Python Conventions:**
- **Functions:** `snake_case` with verbs (e.g., `load_image`, `detect_contours`, `export_svg`)
- **Variables:** `snake_case` with nouns (e.g., `image_data`, `contour_list`, `output_path`)
- **Constants:** `UPPER_SNAKE_CASE` (e.g., `MAX_IMAGE_SIZE`, `DEFAULT_THRESHOLD`, `SUPPORTED_FORMATS`)
- **Classes:** `PascalCase` (e.g., `ImageLoader`, `ContourDetector`, `VectorExporter`)
- **Private members:** Prefix with single underscore (e.g., `_process_internal`, `_cached_data`)
- **Boolean variables:** Start with `is_`, `has_`, `can_` (e.g., `is_valid`, `has_alpha`, `can_vectorize`)

---

## 🧪 Testing Strategy

### Test Structure

**Framework:** pytest with pytest-cov for coverage

**Test Types:**
- **Unit Tests:** Individual functions in isolation (mocked dependencies)
- **Integration Tests:** Module interactions (e.g., loader → detector → exporter)
- **Visual Tests:** Verify output quality by comparing with reference images
- **Performance Tests:** Ensure processing times are acceptable for various image sizes

**Test Coverage Target:** Minimum 80% code coverage

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=wokflower --cov-report=html

# Run specific test file
pytest tests/test_contour_detector.py

# Run with verbose output
pytest -v

# Run tests matching a pattern
pytest -k "contour"
```

### Test Fixtures

Located in `tests/fixtures/sample_images/`:
- Simple geometric shapes (circles, squares, triangles)
- Complex logos with multiple colors
- Photographs with various subjects
- Edge cases (very small, very large, transparent backgrounds)

---

## 🔧 Configuration Management

### Environment Variables

Currently not required for core functionality. May be added in the future for:
- Custom potrace binary path
- Default output directories
- Processing parameters (memory limits, thread count)

**Guidelines:**
- Never commit secrets or API keys to the repository
- Use `.env` files if needed (add to `.gitignore`)
- Document all environment variables in README.md

### Configuration Files

**Current Configuration:**
- `pyproject.toml` - Black, mypy, and build system configuration
- `requirements.txt` - Production dependencies
- `requirements-dev.txt` - Development dependencies (testing, linting)
- `setup.py` - Package metadata and installation
- `.gitignore` - Ignore patterns (cache, output, virtual envs)

**Black Configuration** (in pyproject.toml):
```toml
[tool.black]
line-length = 88
target-version = ['py310']
```

**mypy Configuration** (in pyproject.toml):
```toml
[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
```

---

## 📦 Dependencies

### Adding Dependencies

**Guidelines for AI Assistants:**
1. Only add dependencies when necessary
2. Prefer well-maintained, popular packages
3. Check for security vulnerabilities
4. Document why each dependency is needed
5. Keep dependencies up to date

### Current Dependencies

**Production (requirements.txt):**
```
opencv-python>=4.8.0      # Image processing and contour detection
numpy>=1.24.0             # Numerical operations
Pillow>=10.0.0            # Image I/O and manipulation
pypotrace>=0.2.0          # Raster to vector conversion
svgwrite>=1.4.3           # SVG generation
cairosvg>=2.7.0           # SVG to PNG rendering
click>=8.1.0              # CLI framework (if using Click)
```

**Development (requirements-dev.txt):**
```
pytest>=7.4.0             # Testing framework
pytest-cov>=4.1.0         # Coverage reporting
black>=23.7.0             # Code formatting
flake8>=6.1.0             # Linting
mypy>=1.5.0               # Type checking
```

**System Dependencies:**
- Python 3.10 or higher
- potrace (system binary) - Install via package manager
  - Ubuntu/Debian: `sudo apt-get install potrace`
  - macOS: `brew install potrace`
  - Windows: Download from potrace.sourceforge.net

---

## 🔐 Security Considerations

### Critical Security Practices

1. **Input Validation**
   - Validate all user input on both client and server
   - Use parameterized queries to prevent SQL injection
   - Sanitize input to prevent XSS attacks

2. **Authentication & Authorization**
   - Use secure password hashing (e.g., bcrypt, Argon2)
   - Implement proper session management
   - Use HTTPS for all communications
   - Follow principle of least privilege

3. **Error Handling**
   - Don't expose sensitive information in error messages
   - Log errors securely
   - Handle errors gracefully

4. **Dependencies**
   - Regularly update dependencies
   - Use tools to scan for vulnerabilities (e.g., npm audit, Snyk)
   - Review security advisories

---

## 🤖 AI Assistant Guidelines

### When Working with This Codebase

#### Always Do:
1. ✅ Read files before modifying them
2. ✅ Use TodoWrite tool for complex, multi-step tasks
3. ✅ Make atomic commits with clear messages
4. ✅ Update CLAUDE.md when making structural changes
5. ✅ Write secure code (check for OWASP vulnerabilities)
6. ✅ Keep solutions simple and focused
7. ✅ Test changes when possible
8. ✅ Ask for clarification when requirements are ambiguous

#### Never Do:
1. ❌ Modify code without reading it first
2. ❌ Push to main/master without explicit permission
3. ❌ Add features beyond what was requested
4. ❌ Commit secrets or sensitive data
5. ❌ Create premature abstractions
6. ❌ Add unnecessary comments or docstrings
7. ❌ Switch branches without permission
8. ❌ Skip hooks or use --no-verify

### Task Workflow

1. **Understand** - Read relevant code and context
2. **Plan** - Use TodoWrite for multi-step tasks
3. **Implement** - Make focused, minimal changes
4. **Test** - Verify changes work as expected
5. **Document** - Update docs if needed
6. **Commit** - Create clear, descriptive commits
7. **Push** - Push to the designated branch

### Code References

When referencing code, use the format: `file_path:line_number`

Example: "The authentication logic is in `src/auth/login.js:45`"

---

## 📚 Documentation Standards

### Inline Documentation

- Add comments for complex algorithms or business logic
- Use JSDoc, Python docstrings, or equivalent for public APIs
- Keep comments up-to-date with code changes

### README Updates

When adding features or making significant changes:
1. Update README.md with new setup instructions
2. Document new environment variables
3. Add usage examples for new features
4. Update the feature list

### Updating This File (CLAUDE.md)

**When to Update:**
- Project structure changes (new directories, major refactoring)
- New development tools or workflows are added
- Coding conventions are established or changed
- New security practices are implemented
- Dependencies or technology stack changes

**How to Update:**
1. Find the relevant section
2. Remove "[To be documented]" placeholders
3. Add specific, actionable information
4. Update the "Last Updated" date at the top
5. Commit with message: `docs: update CLAUDE.md with [description]`

---

## 🔄 Continuous Integration / Deployment

[To be documented when CI/CD is set up]

**Expected:**
- Automated testing on pull requests
- Code quality checks (linting, formatting)
- Security scanning
- Automated deployment to staging/production

---

## 📞 Getting Help

### For AI Assistants

If you encounter issues or need clarification:
1. Check this CLAUDE.md file first
2. Review existing code for patterns and conventions
3. Look for README.md or other documentation
4. Check configuration files for setup details
5. Ask the user for clarification on ambiguous requirements

### Resources
- **Repository:** https://github.com/DiSamus/wokflower (or similar)
- **Issues:** [To be documented]
- **Documentation:** [To be documented]

---

## 📝 Changelog

### 2025-12-22
- Updated with full Wokflower project specifications
- Added Python technology stack details
- Documented complete project structure
- Added dependencies and configuration information
- Added project-specific processing algorithms and patterns

### 2025-12-02
- Initial CLAUDE.md creation
- Repository initialized
- Set up structure for future documentation

---

## 🎓 Project-Specific Notes

### Image Processing Pipeline

**Standard Processing Flow:**
1. **Load Image** → Validate format, size, color space
2. **Preprocess** → Resize if needed, convert color space, enhance contrast
3. **Detect Contours** → Apply edge detection, find contours, filter noise
4. **Separate Layers** → Group contours by color, proximity, or hierarchy
5. **Vectorize** → Convert raster contours to vector paths
6. **Export** → Generate SVG/PNG with proper scaling and metadata

### Common Patterns

**Error Handling:**
```python
# Always validate inputs and provide helpful error messages
def load_image(path: str) -> np.ndarray:
    if not os.path.exists(path):
        raise FileNotFoundError(f"Image not found: {path}")

    image = cv2.imread(path)
    if image is None:
        raise ValueError(f"Unable to read image: {path}")

    return image
```

**Resource Management:**
```python
# Use context managers for file operations
with open(output_path, 'wb') as f:
    svg_drawing.write(f)
```

**Configuration:**
```python
# Use dataclasses for configuration objects
from dataclasses import dataclass

@dataclass
class ContourConfig:
    threshold: int = 127
    min_area: int = 100
    max_area: int = 100000
    blur_kernel: tuple[int, int] = (5, 5)
```

### Gotchas and Known Issues

**OpenCV Color Spaces:**
- OpenCV uses BGR by default, not RGB
- Always convert when interfacing with other libraries: `cv2.cvtColor(img, cv2.COLOR_BGR2RGB)`

**Contour Detection:**
- Very small contours are often noise - filter by area
- Contour hierarchy is important for nested shapes (e.g., letters with holes)
- Different threshold values dramatically affect results

**Potrace:**
- Requires binary (black/white) input images
- Works best with clean, high-contrast images
- May need preprocessing (thresholding, morphological operations)

**Memory Usage:**
- Large images can consume significant memory
- Consider downscaling very large images before processing
- Use `cv2.resize()` with appropriate interpolation

### Performance Considerations

**Optimization Strategies:**
1. **Image Resizing** - Process at lower resolution when possible, upscale vectors
2. **Caching** - Cache intermediate results for repeated operations
3. **Parallel Processing** - Use multiprocessing for batch operations
4. **Algorithm Selection** - Choose appropriate contour detection methods based on image type

**Benchmarks to Track:**
- Time to process 1MB image
- Time to process 10MB image
- Memory usage for various image sizes
- SVG generation time vs. image complexity

### Third-Party Integrations

**Current:**
- **potrace** - System binary for vectorization (must be installed separately)

**Potential Future Integrations:**
- **Inkscape** - For advanced SVG manipulation
- **ImageMagick** - For additional image format support
- **GIMP/Krita** - Potential plugin development

---

## 📄 License

[To be documented]

---

**Remember:** This is a living document. Keep it updated as the project evolves. Future AI assistants working on this codebase will rely on this information to work effectively and follow established patterns.
