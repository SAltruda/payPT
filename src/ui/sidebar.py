"""Sidebar navigation widget for PayPT."""

from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QButtonGroup,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class RotatedLabel(QLabel):
    """Label with rotated text for vertical display."""

    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        self.setText(text)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

    def paintEvent(self, event):
        """Paint the label with rotated text."""
        from PyQt6.QtGui import QPainter
        painter = QPainter(self)
        painter.translate(self.width() // 2, self.height() // 2)
        painter.rotate(-90)
        painter.drawText(-self.height() // 2, self.width() // 2 - 5, self.text())


class VerticalButton(QPushButton):
    """Button that displays vertical text."""

    def __init__(self, text: str, emoji: str, parent=None):
        super().__init__(parent)
        self._text = text
        self._emoji = emoji
        self.setCheckable(True)
        self.setFixedWidth(60)
        self.setMinimumHeight(150)

    def paintEvent(self, event):
        """Paint button with vertical text."""
        from PyQt6.QtCore import QRect
        from PyQt6.QtGui import QPainter

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw background
        if self.isChecked():
            painter.fillRect(self.rect(), self.palette().highlight())
            painter.setPen(self.palette().highlightedText().color())
        elif self.underMouse():
            painter.fillRect(self.rect(), self.palette().alternateBase())
            painter.setPen(self.palette().text().color())
        else:
            painter.fillRect(self.rect(), self.palette().base())
            painter.setPen(self.palette().text().color())

        # Draw emoji at top
        emoji_rect = QRect(0, 10, self.width(), 20)
        painter.drawText(emoji_rect, Qt.AlignmentFlag.AlignCenter, self._emoji)

        # Draw rotated text
        painter.save()
        painter.translate(self.width() // 2, self.height() // 2 + 10)
        painter.rotate(-90)

        # Calculate text bounds
        fm = painter.fontMetrics()
        text_width = fm.horizontalAdvance(self._text)
        text_height = fm.height()

        painter.drawText(-text_width // 2, text_height // 2, self._text)
        painter.restore()


class SidebarWidget(QWidget):
    """Left sidebar with navigation tabs."""

    view_changed = pyqtSignal(str)  # "new_expense" or "history"

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self) -> None:
        """Initialize the sidebar UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Create button group for exclusive selection
        self._button_group = QButtonGroup(self)
        self._button_group.setExclusive(True)

        # New Expense button
        self._new_expense_btn = VerticalButton("new expense", "📝")
        self._new_expense_btn.setProperty("view", "new_expense")
        self._new_expense_btn.clicked.connect(lambda: self._on_button_clicked("new_expense"))
        self._button_group.addButton(self._new_expense_btn)
        layout.addWidget(self._new_expense_btn)

        # History button
        self._history_btn = VerticalButton("history", "📊")
        self._history_btn.setProperty("view", "history")
        self._history_btn.clicked.connect(lambda: self._on_button_clicked("history"))
        self._button_group.addButton(self._history_btn)
        layout.addWidget(self._history_btn)

        # Add stretch to push buttons to top
        layout.addStretch()

        # Set initial selection
        self._new_expense_btn.setChecked(True)

        # Set object name for styling
        self.setObjectName("sidebar")

    def _on_button_clicked(self, view_name: str) -> None:
        """Handle button click."""
        self.view_changed.emit(view_name)

    def select_view(self, view_name: str) -> None:
        """Programmatically select a view.

        Args:
            view_name: "new_expense" or "history"
        """
        if view_name == "new_expense":
            self._new_expense_btn.setChecked(True)
            self.view_changed.emit("new_expense")
        elif view_name == "history":
            self._history_btn.setChecked(True)
            self.view_changed.emit("history")
