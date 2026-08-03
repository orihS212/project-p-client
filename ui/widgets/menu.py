from PySide6.QtWidgets import QMenu
from PySide6.QtCore import QEvent, QPoint


class MyMenu(QMenu):
    """Sous-classe de QMenu permettant de bouger l'emplacement du menu."""
    def __init__(self, parent=None, anchor_width=None):
        super().__init__(parent)
        self.anchor_width = anchor_width

    def event(self, event):
        parent_pos = self.parent().mapToGlobal(QPoint(0, 0))
        if event.type() == QEvent.Show:
            offset = self.anchor_width + 15
            self.move(parent_pos - QPoint(offset, -30))
        return super(MyMenu, self).event(event)
