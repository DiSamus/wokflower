"""Processing panel for image operations."""
from typing import Optional

import numpy as np
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QGroupBox,
    QPushButton,
    QLabel,
    QSlider,
    QComboBox,
    QSpinBox,
    QCheckBox,
    QScrollArea,
)
from PySide6.QtCore import Qt, Signal


class ProcessingPanel(QWidget):
    """Panel with image processing controls."""

    process_requested = Signal(np.ndarray)  # Emits processed image

    def __init__(self, parent=None):
        """Initialize processing panel."""
        super().__init__(parent)

        self.current_image: Optional[np.ndarray] = None

        # Setup UI
        self._create_ui()

    def _create_ui(self) -> None:
        """Create UI elements."""
        # Main layout with scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setAlignment(Qt.AlignTop)

        # Preprocessing group
        preprocess_group = QGroupBox("Preprocessing")
        preprocess_layout = QVBoxLayout()

        self.denoise_check = QCheckBox("Denoise")
        self.denoise_check.setChecked(True)
        preprocess_layout.addWidget(self.denoise_check)

        self.enhance_check = QCheckBox("Enhance Contrast")
        self.enhance_check.setChecked(True)
        preprocess_layout.addWidget(self.enhance_check)

        self.sharpen_check = QCheckBox("Sharpen")
        preprocess_layout.addWidget(self.sharpen_check)

        preprocess_group.setLayout(preprocess_layout)
        layout.addWidget(preprocess_group)

        # Vectorization group
        vector_group = QGroupBox("Vectorization")
        vector_layout = QVBoxLayout()

        vector_layout.addWidget(QLabel("Simplification:"))
        self.simplify_slider = QSlider(Qt.Horizontal)
        self.simplify_slider.setRange(0, 100)
        self.simplify_slider.setValue(20)
        self.simplify_slider.setTickPosition(QSlider.TicksBelow)
        self.simplify_slider.setTickInterval(10)
        vector_layout.addWidget(self.simplify_slider)

        self.simplify_label = QLabel("20%")
        self.simplify_slider.valueChanged.connect(
            lambda v: self.simplify_label.setText(f"{v}%")
        )
        vector_layout.addWidget(self.simplify_label)

        self.vectorize_btn = QPushButton("Vectorize Image")
        self.vectorize_btn.clicked.connect(self.vectorize)
        vector_layout.addWidget(self.vectorize_btn)

        vector_group.setLayout(vector_layout)
        layout.addWidget(vector_group)

        # Layer separation group
        layer_group = QGroupBox("Layer Separation")
        layer_layout = QVBoxLayout()

        layer_layout.addWidget(QLabel("Method:"))
        self.layer_method = QComboBox()
        self.layer_method.addItems(["By Color", "By Contour", "By Hue"])
        layer_layout.addWidget(self.layer_method)

        layer_layout.addWidget(QLabel("Number of Layers:"))
        self.layer_count = QSpinBox()
        self.layer_count.setRange(2, 20)
        self.layer_count.setValue(5)
        layer_layout.addWidget(self.layer_count)

        self.separate_btn = QPushButton("Separate Layers")
        self.separate_btn.clicked.connect(self.separate_layers)
        layer_layout.addWidget(self.separate_btn)

        layer_group.setLayout(layer_layout)
        layout.addWidget(layer_group)

        # Contour detection group
        contour_group = QGroupBox("Contour Detection")
        contour_layout = QVBoxLayout()

        contour_layout.addWidget(QLabel("Threshold:"))
        self.threshold_slider = QSlider(Qt.Horizontal)
        self.threshold_slider.setRange(0, 255)
        self.threshold_slider.setValue(127)
        self.threshold_slider.setTickPosition(QSlider.TicksBelow)
        self.threshold_slider.setTickInterval(25)
        contour_layout.addWidget(self.threshold_slider)

        self.threshold_label = QLabel("127")
        self.threshold_slider.valueChanged.connect(
            lambda v: self.threshold_label.setText(str(v))
        )
        contour_layout.addWidget(self.threshold_label)

        contour_layout.addWidget(QLabel("Min Area:"))
        self.min_area = QSpinBox()
        self.min_area.setRange(10, 10000)
        self.min_area.setValue(100)
        self.min_area.setSingleStep(10)
        contour_layout.addWidget(self.min_area)

        self.detect_btn = QPushButton("Detect Contours")
        self.detect_btn.clicked.connect(self.detect_contours)
        contour_layout.addWidget(self.detect_btn)

        contour_group.setLayout(contour_layout)
        layout.addWidget(contour_group)

        # Status
        self.status_label = QLabel("Ready")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        scroll.setWidget(container)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def set_image(self, image: np.ndarray) -> None:
        """Set current image for processing."""
        self.current_image = image.copy()
        self.status_label.setText("Image loaded - ready to process")

    def vectorize(self) -> None:
        """Vectorize current image."""
        if self.current_image is None:
            self.status_label.setText("⚠️ No image loaded")
            return

        try:
            from wokflower.core.vectorizer import Vectorizer
            from wokflower.utils.preprocessing import preprocess_for_vectorization

            self.status_label.setText("🔄 Vectorizing...")
            self.vectorize_btn.setEnabled(False)

            # Preprocess
            image = self.current_image.copy()
            if self.denoise_check.isChecked():
                from wokflower.utils.preprocessing import denoise

                image = denoise(image)

            if self.enhance_check.isChecked():
                from wokflower.utils.preprocessing import enhance_contrast

                image = enhance_contrast(image)

            # Vectorize
            vectorizer = Vectorizer(
                smoothness=self.simplify_slider.value() / 100.0
            )
            svg_path = vectorizer.vectorize(image)

            self.status_label.setText(f"✅ Vectorized! Saved to: {svg_path}")

            # For preview, show contours on original
            from wokflower.core.contour_detector import ContourDetector
            import cv2

            detector = ContourDetector(threshold=127, min_area=self.min_area.value())
            contours = detector.detect(image)
            result = image.copy()
            cv2.drawContours(result, contours, -1, (0, 255, 0), 2)

            self.process_requested.emit(result)

        except Exception as e:
            self.status_label.setText(f"❌ Error: {str(e)}")
        finally:
            self.vectorize_btn.setEnabled(True)

    def separate_layers(self) -> None:
        """Separate image into layers."""
        if self.current_image is None:
            self.status_label.setText("⚠️ No image loaded")
            return

        try:
            from wokflower.core.layer_separator import LayerSeparator

            self.status_label.setText("🔄 Separating layers...")
            self.separate_btn.setEnabled(False)

            separator = LayerSeparator(n_colors=self.layer_count.value())

            # Choose method
            method = self.layer_method.currentText()
            if method == "By Color":
                layers = separator.separate_by_color(self.current_image)
            elif method == "By Contour":
                layers = separator.separate_by_contour(self.current_image)
            else:
                layers = separator.separate_by_hue(self.current_image)

            self.status_label.setText(f"✅ Separated into {len(layers)} layers")

            # Preview: show all layers combined
            result = separator.preview_layers(layers)
            self.process_requested.emit(result)

        except Exception as e:
            self.status_label.setText(f"❌ Error: {str(e)}")
        finally:
            self.separate_btn.setEnabled(True)

    def detect_contours(self) -> None:
        """Detect and draw contours."""
        if self.current_image is None:
            self.status_label.setText("⚠️ No image loaded")
            return

        try:
            from wokflower.core.contour_detector import ContourDetector
            import cv2

            self.status_label.setText("🔄 Detecting contours...")
            self.detect_btn.setEnabled(False)

            detector = ContourDetector(
                threshold=self.threshold_slider.value(),
                min_area=self.min_area.value(),
            )
            contours = detector.detect(self.current_image)

            # Draw contours
            result = self.current_image.copy()
            cv2.drawContours(result, contours, -1, (0, 255, 0), 2)

            self.status_label.setText(f"✅ Found {len(contours)} contours")
            self.process_requested.emit(result)

        except Exception as e:
            self.status_label.setText(f"❌ Error: {str(e)}")
        finally:
            self.detect_btn.setEnabled(True)
