from __future__ import annotations

from pathlib import Path

from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from src.config.config_manager import ConfigManager


class SetupDialog(QDialog):
    """First-launch dialog to select the Dropbox folder path."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.selected_path: str = ""
        self._init_ui()

    def _init_ui(self) -> None:
        self.setWindowTitle("PayPT — First Launch Setup")
        self.setMinimumWidth(500)

        layout = QVBoxLayout(self)

        # Instructions
        label = QLabel("Select the shared Dropbox folder for expense data:")
        layout.addWidget(label)

        # Path input + browse button
        path_layout = QHBoxLayout()
        self._path_input = QLineEdit()
        self._path_input.setReadOnly(True)
        self._path_input.setPlaceholderText("No folder selected...")
        path_layout.addWidget(self._path_input)

        browse_btn = QPushButton("Select Folder...")
        browse_btn.clicked.connect(self._on_browse)
        path_layout.addWidget(browse_btn)
        layout.addLayout(path_layout)

        # Status label
        self._status_label = QLabel("")
        layout.addWidget(self._status_label)

        # OK / Cancel buttons
        self._button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        self._button_box.accepted.connect(self._on_accept)
        self._button_box.rejected.connect(self.reject)
        self._button_box.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)
        layout.addWidget(self._button_box)

    def _on_browse(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Select Dropbox Folder")
        if folder:
            self._path_input.setText(folder)
            is_valid, message = ConfigManager.validate_storage_path(Path(folder))
            if is_valid:
                self._status_label.setText("✓ Folder is writable and ready for PayPT")
                self._status_label.setStyleSheet("color: green;")
                self._button_box.button(QDialogButtonBox.StandardButton.Ok).setEnabled(True)
                self.selected_path = folder
            else:
                self._status_label.setText(f"✗ {message}")
                self._status_label.setStyleSheet("color: red;")
                self._button_box.button(QDialogButtonBox.StandardButton.Ok).setEnabled(False)

    def _on_accept(self) -> None:
        if self.selected_path:
            self.accept()
