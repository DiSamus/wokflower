"""Image viewer widget with zoom and pan capabilities."""
from typing import Optional

import numpy as np
import cv2
from PySide6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsPixmapItem
from PySide6.QtCore import Qt, QRectF, Signal
from PySide6.QtGui import QPixmap, QImage, QWheelEvent, QMouseEvent


class ImageViewer(QGraphicsView):
    """Interactive image viewer with zoom and pan."""

    image_clicked = Signal(int, int)  # x, y coordinates

    def __init__(self, parent=None):
        """Initialize image viewer."""
        super().__init__(parent)

        # Setup scene
        self.scene = QGraphicsScene()
        self.setScene(self.scene)

        # Image item
        self.image_item: Optional[QGraphicsPixmapItem] = None
        self.current_image: Optional[np.ndarray] = None

        # View settings
        self.setRenderHint(self.renderHints())
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorUnderMouse)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setBackgroundBrush(Qt.darkGray)

        # Zoom settings
        self.zoom_factor = 1.15
        self.min_zoom = 0.1
        self.max_zoom = 10.0
        self.current_zoom = 1.0

    def set_image(self, image: np.ndarray) -> None:
        """Set image to display.

        Args:
            image: Image array (BGR or BGRA).
        """
        self.current_image = image.copy()

        # Convert to QPixmap
        pixmap = self._numpy_to_pixmap(image)

        # Clear scene and add image
        self.scene.clear()
        self.image_item = self.scene.addPixmap(pixmap)
        self.scene.setSceneRect(QRectF(pixmap.rect()))

        # Reset view
        self.resetTransform()
        self.current_zoom = 1.0
        self.fit_to_window()

    def _numpy_to_pixmap(self, image: np.ndarray) -> QPixmap:
        """Convert numpy array to QPixmap.

        Args:
            image: Image array.

        Returns:
            QPixmap object.
        """
        # Handle different image formats
        if len(image.shape) == 2:
            # Grayscale
            height, width = image.shape
            bytes_per_line = width
            qimage = QImage(
                image.data, width, height, bytes_per_line, QImage.Format_Grayscale8
            )
        elif image.shape[2] == 3:
            # BGR to RGB
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            height, width, channel = rgb_image.shape
            bytes_per_line = 3 * width
            qimage = QImage(
                rgb_image.data, width, height, bytes_per_line, QImage.Format_RGB888
            )
        elif image.shape[2] == 4:
            # BGRA to RGBA
            rgba_image = cv2.cvtColor(image, cv2.COLOR_BGRA2RGBA)
            height, width, channel = rgba_image.shape
            bytes_per_line = 4 * width
            qimage = QImage(
                rgba_image.data, width, height, bytes_per_line, QImage.Format_RGBA8888
            )
        else:
            raise ValueError(f"Unsupported image format: {image.shape}")

        return QPixmap.fromImage(qimage)

    def wheelEvent(self, event: QWheelEvent) -> None:
        """Handle mouse wheel for zooming."""
        if self.image_item is None:
            return

        # Get zoom direction
        if event.angleDelta().y() > 0:
            factor = self.zoom_factor
        else:
            factor = 1.0 / self.zoom_factor

        # Calculate new zoom
        new_zoom = self.current_zoom * factor

        # Check limits
        if self.min_zoom <= new_zoom <= self.max_zoom:
            self.scale(factor, factor)
            self.current_zoom = new_zoom

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Handle mouse press for click detection."""
        if event.button() == Qt.LeftButton and self.image_item is not None:
            # Get scene coordinates
            scene_pos = self.mapToScene(event.pos())

            # Check if click is on image
            if self.image_item.contains(scene_pos):
                # Emit signal with image coordinates
                x = int(scene_pos.x())
                y = int(scene_pos.y())
                self.image_clicked.emit(x, y)

        super().mousePressEvent(event)

    def zoom_in(self) -> None:
        """Zoom in."""
        if self.image_item is None:
            return

        new_zoom = self.current_zoom * self.zoom_factor
        if new_zoom <= self.max_zoom:
            self.scale(self.zoom_factor, self.zoom_factor)
            self.current_zoom = new_zoom

    def zoom_out(self) -> None:
        """Zoom out."""
        if self.image_item is None:
            return

        new_zoom = self.current_zoom / self.zoom_factor
        if new_zoom >= self.min_zoom:
            self.scale(1.0 / self.zoom_factor, 1.0 / self.zoom_factor)
            self.current_zoom = new_zoom

    def fit_to_window(self) -> None:
        """Fit image to window."""
        if self.image_item is None:
            return

        self.fitInView(self.scene.sceneRect(), Qt.KeepAspectRatio)
        self.current_zoom = 1.0

    def reset_zoom(self) -> None:
        """Reset zoom to 100%."""
        if self.image_item is None:
            return

        self.resetTransform()
        self.current_zoom = 1.0

    def get_current_image(self) -> Optional[np.ndarray]:
        """Get current displayed image.

        Returns:
            Current image array or None.
        """
        return self.current_image.copy() if self.current_image is not None else None
