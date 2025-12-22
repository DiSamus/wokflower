"""Logo bank management and replacement panel."""
from typing import Optional, List
from pathlib import Path

import numpy as np
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGroupBox,
    QPushButton,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QLineEdit,
    QComboBox,
    QDoubleSpinBox,
    QFileDialog,
    QMessageBox,
    QScrollArea,
)
from PySide6.QtCore import Qt, Signal

from wokflower.logo.logo_bank import LogoBank, LogoEntry


class LogoPanel(QWidget):
    """Panel for logo bank management."""

    logo_replaced = Signal(np.ndarray)  # Emits image with replaced logos

    def __init__(self, parent=None):
        """Initialize logo panel."""
        super().__init__(parent)

        self.current_image: Optional[np.ndarray] = None
        self.logo_bank: Optional[LogoBank] = None
        self.bank_path = "logo_bank"

        self._create_ui()
        self._load_bank()

    def _create_ui(self) -> None:
        """Create UI elements."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setAlignment(Qt.AlignTop)

        # Bank info group
        info_group = QGroupBox("Logo Bank")
        info_layout = QVBoxLayout()

        self.bank_info = QLabel("Loading...")
        self.bank_info.setWordWrap(True)
        info_layout.addWidget(self.bank_info)

        btn_layout = QHBoxLayout()
        self.add_logo_btn = QPushButton("Add Logo")
        self.add_logo_btn.clicked.connect(self.add_logo)
        btn_layout.addWidget(self.add_logo_btn)

        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.clicked.connect(self._load_bank)
        btn_layout.addWidget(self.refresh_btn)

        info_layout.addLayout(btn_layout)
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        # Search group
        search_group = QGroupBox("Search Logos")
        search_layout = QVBoxLayout()

        search_layout.addWidget(QLabel("Search:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Enter name or tag...")
        self.search_input.textChanged.connect(self._update_logo_list)
        search_layout.addWidget(self.search_input)

        search_layout.addWidget(QLabel("Category:"))
        self.category_filter = QComboBox()
        self.category_filter.addItems(["All", "brands", "custom", "templates"])
        self.category_filter.currentTextChanged.connect(self._update_logo_list)
        search_layout.addWidget(self.category_filter)

        search_group.setLayout(search_layout)
        layout.addWidget(search_group)

        # Logo list
        list_group = QGroupBox("Available Logos")
        list_layout = QVBoxLayout()

        self.logo_list = QListWidget()
        self.logo_list.itemClicked.connect(self.on_logo_selected)
        list_layout.addWidget(self.logo_list)

        self.logo_details = QLabel("Select a logo")
        self.logo_details.setWordWrap(True)
        list_layout.addWidget(self.logo_details)

        list_group.setLayout(list_layout)
        layout.addWidget(list_group)

        # Matching group
        match_group = QGroupBox("Logo Matching")
        match_layout = QVBoxLayout()

        match_layout.addWidget(QLabel("Similarity Threshold:"))
        self.threshold_spin = QDoubleSpinBox()
        self.threshold_spin.setRange(0.0, 1.0)
        self.threshold_spin.setSingleStep(0.05)
        self.threshold_spin.setValue(0.7)
        match_layout.addWidget(self.threshold_spin)

        self.match_btn = QPushButton("Match in Image")
        self.match_btn.clicked.connect(self.match_logo)
        self.match_btn.setEnabled(False)
        match_layout.addWidget(self.match_btn)

        self.replace_btn = QPushButton("Replace All Matches")
        self.replace_btn.clicked.connect(self.replace_logos)
        self.replace_btn.setEnabled(False)
        match_layout.addWidget(self.replace_btn)

        match_group.setLayout(match_layout)
        layout.addWidget(match_group)

        # Status
        self.status_label = QLabel("Ready")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        scroll.setWidget(container)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def _load_bank(self) -> None:
        """Load or reload logo bank."""
        try:
            self.logo_bank = LogoBank(bank_path=self.bank_path)
            stats = self.logo_bank.get_statistics()

            self.bank_info.setText(
                f"📚 Logo Bank: {self.bank_path}\n"
                f"Total logos: {stats['total_logos']}\n"
                f"Brands: {stats['by_category'].get('brands', 0)} | "
                f"Custom: {stats['by_category'].get('custom', 0)} | "
                f"Templates: {stats['by_category'].get('templates', 0)}"
            )

            self._update_logo_list()
            self.status_label.setText("✅ Logo bank loaded")

        except Exception as e:
            self.bank_info.setText(f"⚠️ Error loading bank: {str(e)}")
            self.status_label.setText("❌ Failed to load logo bank")

    def _update_logo_list(self) -> None:
        """Update logo list based on filters."""
        if not self.logo_bank:
            return

        self.logo_list.clear()

        # Get filter values
        query = self.search_input.text()
        category = self.category_filter.currentText()
        category = None if category == "All" else category

        # Search logos
        logos = self.logo_bank.search_logos(query=query, category=category)

        # Populate list
        for logo in logos:
            item_text = f"{logo.name} [{logo.category}]"
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, logo.name)  # Store logo name
            self.logo_list.addItem(item)

        if not logos:
            self.logo_details.setText("No logos found")

    def on_logo_selected(self, item: QListWidgetItem) -> None:
        """Handle logo selection."""
        if not self.logo_bank:
            return

        logo_name = item.data(Qt.UserRole)
        logo = self.logo_bank.get_logo(logo_name)

        if logo:
            tags_str = ", ".join(logo.tags) if logo.tags else "None"
            metadata = logo.metadata

            self.logo_details.setText(
                f"📋 {logo.name}\n"
                f"Category: {logo.category}\n"
                f"Tags: {tags_str}\n"
                f"Size: {metadata.get('width', '?')}x{metadata.get('height', '?')}\n"
                f"Description: {logo.description if logo.description else 'N/A'}"
            )

            self.match_btn.setEnabled(self.current_image is not None)
            self.replace_btn.setEnabled(False)

    def set_image(self, image: np.ndarray) -> None:
        """Set current image."""
        self.current_image = image.copy()
        current_item = self.logo_list.currentItem()
        if current_item:
            self.match_btn.setEnabled(True)

    def add_logo(self) -> None:
        """Add new logo to bank."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Logo Image",
            "",
            "Images (*.png *.jpg *.jpeg *.svg);;All Files (*)",
        )

        if not file_path:
            return

        # Get logo name
        from PySide6.QtWidgets import QInputDialog

        name, ok = QInputDialog.getText(
            self, "Logo Name", "Enter logo name:"
        )
        if not ok or not name:
            return

        # Get category
        category, ok = QInputDialog.getItem(
            self,
            "Category",
            "Select category:",
            ["brands", "custom", "templates"],
            0,
            False,
        )
        if not ok:
            return

        try:
            if not self.logo_bank:
                self.logo_bank = LogoBank(bank_path=self.bank_path)

            self.logo_bank.add_logo(
                logo_path=file_path,
                name=name,
                category=category,
            )

            self._load_bank()
            self.status_label.setText(f"✅ Added logo: {name}")

        except Exception as e:
            QMessageBox.critical(
                self, "Error", f"Failed to add logo:\n{str(e)}"
            )

    def match_logo(self) -> None:
        """Match selected logo in image."""
        if not self.current_image or not self.logo_bank:
            return

        current_item = self.logo_list.currentItem()
        if not current_item:
            return

        try:
            from wokflower.logo.logo_matcher import LogoMatcher

            logo_name = current_item.data(Qt.UserRole)
            logo_path = self.logo_bank.get_logo_path(logo_name)

            if not logo_path:
                self.status_label.setText("⚠️ Logo file not found")
                return

            self.status_label.setText("🔄 Matching logo...")
            self.match_btn.setEnabled(False)

            matcher = LogoMatcher()
            matches = matcher.find_matches(
                self.current_image,
                logo_path,
                threshold=self.threshold_spin.value(),
            )

            if matches:
                self.status_label.setText(
                    f"✅ Found {len(matches)} matches (avg similarity: {sum(m.similarity for m in matches)/len(matches):.2f})"
                )
                self.replace_btn.setEnabled(True)

                # Draw matches on image
                import cv2

                result = self.current_image.copy()
                for match in matches:
                    x, y, w, h = match.bbox
                    cv2.rectangle(result, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    cv2.putText(
                        result,
                        f"{match.similarity:.2f}",
                        (x, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.5,
                        (0, 255, 0),
                        2,
                    )

                self.logo_replaced.emit(result)
            else:
                self.status_label.setText("❌ No matches found")
                self.replace_btn.setEnabled(False)

        except Exception as e:
            self.status_label.setText(f"❌ Error: {str(e)}")
        finally:
            self.match_btn.setEnabled(True)

    def replace_logos(self) -> None:
        """Replace all matched logos."""
        if not self.current_image or not self.logo_bank:
            return

        current_item = self.logo_list.currentItem()
        if not current_item:
            return

        try:
            from wokflower.logo.logo_replacer import LogoReplacer

            logo_name = current_item.data(Qt.UserRole)
            logo_path = self.logo_bank.get_logo_path(logo_name)

            if not logo_path:
                self.status_label.setText("⚠️ Logo file not found")
                return

            self.status_label.setText("🔄 Replacing logos...")
            self.replace_btn.setEnabled(False)

            replacer = LogoReplacer()
            result = replacer.replace_multiple(
                self.current_image,
                logo_path,
                threshold=self.threshold_spin.value(),
            )

            self.logo_replaced.emit(result)
            self.status_label.setText("✅ Logos replaced!")

        except Exception as e:
            self.status_label.setText(f"❌ Error: {str(e)}")
        finally:
            self.replace_btn.setEnabled(True)
