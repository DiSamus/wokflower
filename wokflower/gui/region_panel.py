"""Region detection and selection panel."""
from typing import Optional, List

import numpy as np
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QGroupBox,
    QPushButton,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QComboBox,
    QSpinBox,
    QCheckBox,
    QScrollArea,
)
from PySide6.QtCore import Qt, Signal

from wokflower.regions.region_detector import Region, RegionType


class RegionPanel(QWidget):
    """Panel for region detection and management."""

    regions_detected = Signal(np.ndarray)  # Emits annotated image

    def __init__(self, parent=None):
        """Initialize region panel."""
        super().__init__(parent)

        self.current_image: Optional[np.ndarray] = None
        self.detected_regions: List[Region] = []

        self._create_ui()

    def _create_ui(self) -> None:
        """Create UI elements."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setAlignment(Qt.AlignTop)

        # Detection group
        detect_group = QGroupBox("Region Detection")
        detect_layout = QVBoxLayout()

        detect_layout.addWidget(QLabel("Detection Type:"))
        self.detect_type = QComboBox()
        self.detect_type.addItems(["All Regions", "Logos Only", "Text Only", "Shapes Only"])
        detect_layout.addWidget(self.detect_type)

        detect_layout.addWidget(QLabel("Min Area:"))
        self.min_area = QSpinBox()
        self.min_area.setRange(100, 50000)
        self.min_area.setValue(500)
        self.min_area.setSingleStep(100)
        detect_layout.addWidget(self.min_area)

        self.classify_check = QCheckBox("Classify Regions")
        self.classify_check.setChecked(True)
        detect_layout.addWidget(self.classify_check)

        self.detect_btn = QPushButton("Detect Regions")
        self.detect_btn.clicked.connect(self.detect_regions)
        detect_layout.addWidget(self.detect_btn)

        detect_group.setLayout(detect_layout)
        layout.addWidget(detect_group)

        # Regions list
        list_group = QGroupBox("Detected Regions")
        list_layout = QVBoxLayout()

        self.region_list = QListWidget()
        self.region_list.itemClicked.connect(self.on_region_selected)
        list_layout.addWidget(self.region_list)

        self.region_info = QLabel("No regions detected")
        self.region_info.setWordWrap(True)
        list_layout.addWidget(self.region_info)

        list_group.setLayout(list_layout)
        layout.addWidget(list_group)

        # Actions group
        action_group = QGroupBox("Actions")
        action_layout = QVBoxLayout()

        self.extract_btn = QPushButton("Extract Selected")
        self.extract_btn.clicked.connect(self.extract_region)
        self.extract_btn.setEnabled(False)
        action_layout.addWidget(self.extract_btn)

        self.extract_all_btn = QPushButton("Extract All")
        self.extract_all_btn.clicked.connect(self.extract_all)
        self.extract_all_btn.setEnabled(False)
        action_layout.addWidget(self.extract_all_btn)

        self.highlight_btn = QPushButton("Highlight All")
        self.highlight_btn.clicked.connect(self.highlight_all)
        self.highlight_btn.setEnabled(False)
        action_layout.addWidget(self.highlight_btn)

        action_group.setLayout(action_layout)
        layout.addWidget(action_group)

        # Status
        self.status_label = QLabel("Ready")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        scroll.setWidget(container)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def set_image(self, image: np.ndarray) -> None:
        """Set current image."""
        self.current_image = image.copy()
        self.detected_regions = []
        self.region_list.clear()
        self.region_info.setText("Image loaded - ready to detect regions")
        self.extract_btn.setEnabled(False)
        self.extract_all_btn.setEnabled(False)
        self.highlight_btn.setEnabled(False)

    def detect_regions(self) -> None:
        """Detect regions in current image."""
        if self.current_image is None:
            self.status_label.setText("⚠️ No image loaded")
            return

        try:
            from wokflower.regions.region_detector import RegionDetector
            from wokflower.regions.region_classifier import RegionClassifier

            self.status_label.setText("🔄 Detecting regions...")
            self.detect_btn.setEnabled(False)

            detector = RegionDetector(min_area=self.min_area.value())

            # Detect based on type
            detect_type = self.detect_type.currentText()
            if detect_type == "All Regions":
                regions = detector.detect_all_regions(self.current_image)
            elif detect_type == "Logos Only":
                regions = detector.detect_logos(self.current_image)
            elif detect_type == "Text Only":
                regions = detector.detect_text_regions(self.current_image)
            else:  # Shapes Only
                regions = detector.detect_shapes(self.current_image)

            # Classify if requested
            if self.classify_check.isChecked() and regions:
                classifier = RegionClassifier()
                regions = classifier.classify_regions(self.current_image, regions)

            self.detected_regions = regions
            self._update_region_list()

            # Draw regions on image
            result = self._draw_regions(self.current_image, regions)
            self.regions_detected.emit(result)

            self.status_label.setText(f"✅ Detected {len(regions)} regions")
            self.extract_all_btn.setEnabled(len(regions) > 0)
            self.highlight_btn.setEnabled(len(regions) > 0)

        except Exception as e:
            self.status_label.setText(f"❌ Error: {str(e)}")
        finally:
            self.detect_btn.setEnabled(True)

    def _update_region_list(self) -> None:
        """Update region list widget."""
        self.region_list.clear()

        for i, region in enumerate(self.detected_regions):
            type_name = region.region_type.value if region.region_type else "unknown"
            confidence = region.confidence if region.confidence else 0.0
            x, y, w, h = region.bbox

            item_text = f"{i+1}. {type_name.upper()} - {w}x{h} ({confidence:.2f})"
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, i)  # Store index
            self.region_list.addItem(item)

        if self.detected_regions:
            self.region_info.setText(
                f"Total: {len(self.detected_regions)} regions\n"
                f"Click to select and extract"
            )

    def _draw_regions(self, image: np.ndarray, regions: List[Region]) -> np.ndarray:
        """Draw regions on image."""
        import cv2

        result = image.copy()

        for i, region in enumerate(regions):
            x, y, w, h = region.bbox

            # Color based on type
            if region.region_type == RegionType.LOGO:
                color = (0, 255, 0)  # Green
            elif region.region_type == RegionType.TEXT:
                color = (255, 0, 0)  # Blue
            elif region.region_type == RegionType.SHAPE:
                color = (0, 0, 255)  # Red
            else:
                color = (255, 255, 0)  # Cyan

            # Draw bounding box
            cv2.rectangle(result, (x, y), (x + w, y + h), color, 2)

            # Draw label
            label = f"{i+1}"
            cv2.putText(
                result,
                label,
                (x, y - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                2,
            )

        return result

    def on_region_selected(self, item: QListWidgetItem) -> None:
        """Handle region selection."""
        idx = item.data(Qt.UserRole)
        region = self.detected_regions[idx]

        type_name = region.region_type.value if region.region_type else "unknown"
        x, y, w, h = region.bbox

        self.region_info.setText(
            f"Region {idx+1}\n"
            f"Type: {type_name}\n"
            f"Position: ({x}, {y})\n"
            f"Size: {w}x{h}\n"
            f"Area: {region.area}\n"
            f"Confidence: {region.confidence:.2f}"
        )

        self.extract_btn.setEnabled(True)

    def extract_region(self) -> None:
        """Extract selected region."""
        current_item = self.region_list.currentItem()
        if not current_item:
            return

        try:
            from wokflower.regions.region_extractor import RegionExtractor

            idx = current_item.data(Qt.UserRole)
            region = self.detected_regions[idx]

            extractor = RegionExtractor()
            extracted = extractor.extract_region(
                self.current_image, region, padding=10
            )

            # Save to file
            import cv2
            from pathlib import Path

            output_dir = Path("extracted_regions")
            output_dir.mkdir(exist_ok=True)

            filename = f"region_{idx+1}_{region.region_type.value}.png"
            output_path = output_dir / filename

            cv2.imwrite(str(output_path), extracted)

            self.status_label.setText(f"✅ Saved: {output_path}")

        except Exception as e:
            self.status_label.setText(f"❌ Error: {str(e)}")

    def extract_all(self) -> None:
        """Extract all regions."""
        if not self.detected_regions:
            return

        try:
            from wokflower.regions.region_extractor import RegionExtractor
            from pathlib import Path

            extractor = RegionExtractor()
            output_dir = Path("extracted_regions")
            output_dir.mkdir(exist_ok=True)

            saved = extractor.save_regions(
                self.current_image,
                self.detected_regions,
                str(output_dir),
                prefix="region",
            )

            self.status_label.setText(f"✅ Saved {len(saved)} regions to {output_dir}")

        except Exception as e:
            self.status_label.setText(f"❌ Error: {str(e)}")

    def highlight_all(self) -> None:
        """Highlight all regions."""
        if not self.detected_regions:
            return

        result = self._draw_regions(self.current_image, self.detected_regions)
        self.regions_detected.emit(result)
        self.status_label.setText("✅ Highlighted all regions")
