from PySide6.QtWidgets import QScrollBar
from PySide6.QtCore import QTimer


class AutoHideScrollBar(QScrollBar):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.timer = QTimer()
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.hide_handle)
        self.valueChanged.connect(self.show_handle)

    def show_handle(self):
        self.setProperty("scrolling", True)
        self.style().unpolish(self)
        self.style().polish(self)
        self.timer.start(750)  # ms

    def hide_handle(self):
        self.setProperty("scrolling", False)
        self.style().unpolish(self)
        self.style().polish(self)
    