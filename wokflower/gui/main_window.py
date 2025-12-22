"""Main window for Wokflower desktop application."""
import sys
from pathlib import Path
from typing import Optional

from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QMenuBar,
    QMenu,
    QFileDialog,
    QMessageBox,
    QTabWidget,
    QStatusBar,
)
from PySide6.QtCore import Qt, QSettings
from PySide6.QtGui import QAction, QKeySequence
import numpy as np

from wokflower.gui.image_viewer import ImageViewer
from wokflower.gui.processing_panel import ProcessingPanel
from wokflower.gui.logo_panel import LogoPanel
from wokflower.gui.region_panel import RegionPanel


class MainWindow(QMainWindow):
    """Main application window for Wokflower."""

    def __init__(self):
        """Initialize main window."""
        super().__init__()
        self.setWindowTitle("Wokflower - Image Processing for Decals")
        self.setGeometry(100, 100, 1400, 900)

        # Settings
        self.settings = QSettings("Wokflower", "WokflowerApp")

        # Current state
        self.current_image: Optional[np.ndarray] = None
        self.current_path: Optional[str] = None
        self.processed_image: Optional[np.ndarray] = None

        # Setup UI
        self._create_menu_bar()
        self._create_central_widget()
        self._create_status_bar()
        self._restore_settings()

    def _create_menu_bar(self) -> None:
        """Create menu bar."""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("&File")

        open_action = QAction("&Open Image...", self)
        open_action.setShortcut(QKeySequence.Open)
        open_action.triggered.connect(self.open_image)
        file_menu.addAction(open_action)

        save_action = QAction("&Save As...", self)
        save_action.setShortcut(QKeySequence.Save)
        save_action.triggered.connect(self.save_image)
        file_menu.addAction(save_action)

        file_menu.addSeparator()

        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Edit menu
        edit_menu = menubar.addMenu("&Edit")

        undo_action = QAction("&Undo", self)
        undo_action.setShortcut(QKeySequence.Undo)
        undo_action.setEnabled(False)
        edit_menu.addAction(undo_action)

        redo_action = QAction("&Redo", self)
        redo_action.setShortcut(QKeySequence.Redo)
        redo_action.setEnabled(False)
        edit_menu.addAction(redo_action)

        # View menu
        view_menu = menubar.addMenu("&View")

        zoom_in_action = QAction("Zoom &In", self)
        zoom_in_action.setShortcut(QKeySequence.ZoomIn)
        zoom_in_action.triggered.connect(self.image_viewer.zoom_in)
        view_menu.addAction(zoom_in_action)

        zoom_out_action = QAction("Zoom &Out", self)
        zoom_out_action.setShortcut(QKeySequence.ZoomOut)
        zoom_out_action.triggered.connect(self.image_viewer.zoom_out)
        view_menu.addAction(zoom_out_action)

        fit_action = QAction("&Fit to Window", self)
        fit_action.setShortcut("Ctrl+0")
        fit_action.triggered.connect(self.image_viewer.fit_to_window)
        view_menu.addAction(fit_action)

        # Help menu
        help_menu = menubar.addMenu("&Help")

        about_action = QAction("&About Wokflower", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def _create_central_widget(self) -> None:
        """Create central widget with main layout."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)

        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Horizontal)

        # Left: Image viewer
        self.image_viewer = ImageViewer()
        splitter.addWidget(self.image_viewer)

        # Right: Control panel with tabs
        control_tabs = QTabWidget()

        # Processing tab
        self.processing_panel = ProcessingPanel()
        self.processing_panel.process_requested.connect(self.on_process_image)
        control_tabs.addTab(self.processing_panel, "Processing")

        # Region detection tab
        self.region_panel = RegionPanel()
        self.region_panel.regions_detected.connect(self.on_regions_detected)
        control_tabs.addTab(self.region_panel, "Regions")

        # Logo bank tab
        self.logo_panel = LogoPanel()
        self.logo_panel.logo_replaced.connect(self.on_logo_replaced)
        control_tabs.addTab(self.logo_panel, "Logo Bank")

        splitter.addWidget(control_tabs)

        # Set initial sizes (70% image viewer, 30% controls)
        splitter.setSizes([1000, 400])

        main_layout.addWidget(splitter)

    def _create_status_bar(self) -> None:
        """Create status bar."""
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Ready")

    def _restore_settings(self) -> None:
        """Restore window settings."""
        geometry = self.settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)

        state = self.settings.value("windowState")
        if state:
            self.restoreState(state)

    def closeEvent(self, event) -> None:
        """Save settings on close."""
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("windowState", self.saveState())
        super().closeEvent(event)

    def open_image(self) -> None:
        """Open image file dialog."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Image",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tiff *.svg);;All Files (*)",
        )

        if file_path:
            try:
                from wokflower.core.image_loader import ImageLoader

                loader = ImageLoader()
                image = loader.load(file_path)

                self.current_image = image
                self.current_path = file_path
                self.image_viewer.set_image(image)

                # Update panels
                self.processing_panel.set_image(image)
                self.region_panel.set_image(image)
                self.logo_panel.set_image(image)

                self.statusBar.showMessage(f"Loaded: {Path(file_path).name}")
            except Exception as e:
                QMessageBox.critical(
                    self, "Error", f"Failed to load image:\n{str(e)}"
                )

    def save_image(self) -> None:
        """Save current image."""
        if self.current_image is None:
            QMessageBox.warning(self, "Warning", "No image to save")
            return

        file_path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Save Image",
            "",
            "PNG (*.png);;JPEG (*.jpg);;SVG (*.svg);;All Files (*)",
        )

        if file_path:
            try:
                from wokflower.core.exporter import Exporter

                exporter = Exporter()

                # Determine which image to save
                image_to_save = (
                    self.processed_image
                    if self.processed_image is not None
                    else self.current_image
                )

                if file_path.endswith(".svg"):
                    exporter.export_svg(image_to_save, file_path)
                else:
                    exporter.export_raster(image_to_save, file_path)

                self.statusBar.showMessage(f"Saved: {Path(file_path).name}")
            except Exception as e:
                QMessageBox.critical(
                    self, "Error", f"Failed to save image:\n{str(e)}"
                )

    def on_process_image(self, result_image: np.ndarray) -> None:
        """Handle processed image from processing panel."""
        self.processed_image = result_image
        self.image_viewer.set_image(result_image)
        self.statusBar.showMessage("Processing complete")

    def on_regions_detected(self, annotated_image: np.ndarray) -> None:
        """Handle regions detected from region panel."""
        self.image_viewer.set_image(annotated_image)
        self.statusBar.showMessage("Regions detected")

    def on_logo_replaced(self, result_image: np.ndarray) -> None:
        """Handle logo replacement from logo panel."""
        self.processed_image = result_image
        self.image_viewer.set_image(result_image)
        self.statusBar.showMessage("Logo replaced")

    def show_about(self) -> None:
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About Wokflower",
            """<h3>Wokflower v0.1.0</h3>
            <p>Image processing tool for creating decals and stickers.</p>
            <p><b>Features:</b></p>
            <ul>
            <li>Automatic contour detection</li>
            <li>Raster to vector conversion</li>
            <li>Layer separation</li>
            <li>Region detection and extraction</li>
            <li>Logo bank and matching</li>
            <li>Export to SVG/PNG formats</li>
            </ul>
            <p>© 2025 Wokflower Contributors</p>
            """,
        )


def main():
    """Main entry point for GUI application."""
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    app.setApplicationName("Wokflower")
    app.setOrganizationName("Wokflower")

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
