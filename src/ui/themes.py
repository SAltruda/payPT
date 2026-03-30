"""Theme management for PayPT application."""

from PyQt6.QtWidgets import QApplication


class ThemeManager:
    """Manages application themes (light and dark modes)."""

    LIGHT_THEME = """
    /* Light Theme */
    QWidget {
        background-color: #ffffff;
        color: #000000;
    }

    QMainWindow {
        background-color: #f5f5f5;
    }

    QGroupBox {
        border: 1px solid #ddd;
        border-radius: 4px;
        margin-top: 8px;
        padding-top: 8px;
        font-weight: bold;
        background-color: #ffffff;
    }

    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px;
    }

    QLineEdit, QComboBox, QDateEdit {
        padding: 6px;
        border: 1px solid #ccc;
        border-radius: 4px;
        background-color: #ffffff;
        color: #000000;
    }

    QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
        border: 1px solid #2196F3;
    }

    QPushButton {
        padding: 8px 16px;
        border: 1px solid #ccc;
        border-radius: 4px;
        background-color: #f8f8f8;
        color: #000000;
    }

    QPushButton:hover {
        background-color: #e0e0e0;
    }

    QPushButton:pressed {
        background-color: #d0d0d0;
    }

    QTableWidget {
        background-color: #ffffff;
        alternate-background-color: #f9f9f9;
        border: 1px solid #ddd;
        gridline-color: #e0e0e0;
    }

    QHeaderView::section {
        background-color: #f0f0f0;
        padding: 6px;
        border: none;
        border-right: 1px solid #ddd;
        border-bottom: 1px solid #ddd;
        font-weight: bold;
    }

    QTableWidget::item:selected {
        background-color: #2196F3;
        color: #ffffff;
    }

    QTabWidget::pane {
        border: 1px solid #ddd;
        background-color: #ffffff;
    }

    QTabBar::tab {
        background-color: #f0f0f0;
        border: 1px solid #ddd;
        border-bottom: none;
        padding: 8px 16px;
        margin-right: 2px;
    }

    QTabBar::tab:selected {
        background-color: #ffffff;
        border-bottom: 1px solid #ffffff;
    }

    QTabBar::tab:hover {
        background-color: #e0e0e0;
    }

    QProgressBar {
        border: 1px solid #ddd;
        border-radius: 4px;
        text-align: center;
        background-color: #f0f0f0;
    }

    QProgressBar::chunk {
        background-color: #2196F3;
        border-radius: 3px;
    }

    QScrollBar:vertical {
        border: none;
        background-color: #f0f0f0;
        width: 12px;
        margin: 0;
    }

    QScrollBar::handle:vertical {
        background-color: #c0c0c0;
        min-height: 20px;
        border-radius: 6px;
    }

    QScrollBar::handle:vertical:hover {
        background-color: #a0a0a0;
    }

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0;
    }

    QScrollBar:horizontal {
        border: none;
        background-color: #f0f0f0;
        height: 12px;
        margin: 0;
    }

    QScrollBar::handle:horizontal {
        background-color: #c0c0c0;
        min-width: 20px;
        border-radius: 6px;
    }

    QScrollBar::handle:horizontal:hover {
        background-color: #a0a0a0;
    }

    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0;
    }

    QMenu {
        background-color: #ffffff;
        border: 1px solid #ccc;
    }

    QMenu::item {
        padding: 6px 20px;
    }

    QMenu::item:selected {
        background-color: #2196F3;
        color: #ffffff;
    }

    QStatusBar {
        background-color: #f0f0f0;
        border-top: 1px solid #ddd;
    }

    /* Sidebar Navigation */
    QWidget#sidebar {
        background-color: #f8f8f8;
        border-right: 1px solid #ddd;
    }

    QWidget#sidebar QPushButton {
        border: none;
        border-bottom: 1px solid #e0e0e0;
        font-size: 12px;
    }

    /* Receipt Viewer */
    QWidget#receiptViewer {
        background-color: #ffffff;
        border: 1px solid #ddd;
        border-radius: 4px;
    }
    """

    DARK_THEME = """
    /* Dark Theme */
    QWidget {
        background-color: #1e1e1e;
        color: #e0e0e0;
    }

    QMainWindow {
        background-color: #121212;
    }

    QGroupBox {
        border: 1px solid #444;
        border-radius: 4px;
        margin-top: 8px;
        padding-top: 8px;
        font-weight: bold;
        background-color: #2a2a2a;
        color: #e0e0e0;
    }

    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px;
    }

    QLineEdit, QComboBox, QDateEdit {
        padding: 6px;
        border: 1px solid #444;
        border-radius: 4px;
        background-color: #2a2a2a;
        color: #e0e0e0;
    }

    QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
        border: 1px solid #2196F3;
    }

    QComboBox::drop-down {
        border: none;
        background-color: #3a3a3a;
    }

    QComboBox::down-arrow {
        image: none;
        border-left: 4px solid transparent;
        border-right: 4px solid transparent;
        border-top: 5px solid #e0e0e0;
        margin-right: 5px;
    }

    QComboBox QAbstractItemView {
        background-color: #2a2a2a;
        color: #e0e0e0;
        selection-background-color: #2196F3;
        border: 1px solid #444;
    }

    QDateEdit::drop-down {
        background-color: #3a3a3a;
    }

    QPushButton {
        padding: 8px 16px;
        border: 1px solid #444;
        border-radius: 4px;
        background-color: #3a3a3a;
        color: #e0e0e0;
    }

    QPushButton:hover {
        background-color: #4a4a4a;
    }

    QPushButton:pressed {
        background-color: #2a2a2a;
    }

    QTableWidget {
        background-color: #1e1e1e;
        alternate-background-color: #252525;
        border: 1px solid #444;
        gridline-color: #333;
        color: #e0e0e0;
    }

    QHeaderView::section {
        background-color: #2a2a2a;
        padding: 6px;
        border: none;
        border-right: 1px solid #444;
        border-bottom: 1px solid #444;
        font-weight: bold;
        color: #e0e0e0;
    }

    QTableWidget::item:selected {
        background-color: #2196F3;
        color: #ffffff;
    }

    QTabWidget::pane {
        border: 1px solid #444;
        background-color: #1e1e1e;
    }

    QTabBar::tab {
        background-color: #2a2a2a;
        border: 1px solid #444;
        border-bottom: none;
        padding: 8px 16px;
        margin-right: 2px;
        color: #e0e0e0;
    }

    QTabBar::tab:selected {
        background-color: #1e1e1e;
        border-bottom: 1px solid #1e1e1e;
    }

    QTabBar::tab:hover {
        background-color: #3a3a3a;
    }

    QProgressBar {
        border: 1px solid #444;
        border-radius: 4px;
        text-align: center;
        background-color: #2a2a2a;
        color: #e0e0e0;
    }

    QProgressBar::chunk {
        background-color: #2196F3;
        border-radius: 3px;
    }

    QScrollBar:vertical {
        border: none;
        background-color: #2a2a2a;
        width: 12px;
        margin: 0;
    }

    QScrollBar::handle:vertical {
        background-color: #555;
        min-height: 20px;
        border-radius: 6px;
    }

    QScrollBar::handle:vertical:hover {
        background-color: #666;
    }

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0;
    }

    QScrollBar:horizontal {
        border: none;
        background-color: #2a2a2a;
        height: 12px;
        margin: 0;
    }

    QScrollBar::handle:horizontal {
        background-color: #555;
        min-width: 20px;
        border-radius: 6px;
    }

    QScrollBar::handle:horizontal:hover {
        background-color: #666;
    }

    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0;
    }

    QMenu {
        background-color: #2a2a2a;
        border: 1px solid #444;
        color: #e0e0e0;
    }

    QMenu::item {
        padding: 6px 20px;
    }

    QMenu::item:selected {
        background-color: #2196F3;
        color: #ffffff;
    }

    QStatusBar {
        background-color: #2a2a2a;
        border-top: 1px solid #444;
        color: #e0e0e0;
    }

    QLabel {
        color: #e0e0e0;
    }

    QCheckBox {
        color: #e0e0e0;
    }

    QDialog {
        background-color: #1e1e1e;
    }

    /* Sidebar Navigation */
    QWidget#sidebar {
        background-color: #252525;
        border-right: 1px solid #444;
    }

    QWidget#sidebar QPushButton {
        border: none;
        border-bottom: 1px solid #333;
        font-size: 12px;
    }

    /* Receipt Viewer */
    QWidget#receiptViewer {
        background-color: #1e1e1e;
        border: 1px solid #444;
        border-radius: 4px;
    }
    """

    @staticmethod
    def apply_theme(app: QApplication, dark_mode: bool = False) -> None:
        """Apply theme to the application.

        Args:
            app: QApplication instance
            dark_mode: True for dark theme, False for light theme
        """
        if dark_mode:
            app.setStyleSheet(ThemeManager.DARK_THEME)
        else:
            app.setStyleSheet(ThemeManager.LIGHT_THEME)

    @staticmethod
    def is_dark_mode(app: QApplication) -> bool:
        """Check if dark mode is currently active."""
        return ThemeManager.DARK_THEME in app.styleSheet()
