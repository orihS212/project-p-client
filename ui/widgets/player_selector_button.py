from PySide6.QtGui import QPixmap, QIcon
from PySide6.QtWidgets import QToolButton
from PySide6.QtCore import Signal

from ui.widgets.menu import MyMenu
from constants.paths import BURGER_MENU_PATH, BURGER_MENU_HOVER_PATH


class PlayerSelectorButton(QToolButton):
    player_selected = Signal(str, str)

    def __init__(self, players: list[dict], anchor_width=None, parent=None):
        super().__init__(parent)
        self.setProperty("role", "player-selector")
        self.setPopupMode(QToolButton.InstantPopup)

        self.normal_icon = QPixmap(BURGER_MENU_PATH)
        self.hover_icon = QPixmap(BURGER_MENU_HOVER_PATH)

        self.setIcon(QIcon(self.normal_icon))

        self._menu = MyMenu(self, anchor_width=anchor_width)
        self._menu.setObjectName("PlayerSelectorMenu")
        self.setMenu(self._menu)


        for player in players:
            game_name = player["gameName"]
            tag_line = player["tagLine"]
            action = self._menu.addAction(f"{game_name}")
            action.triggered.connect(
                lambda checked=False, gn=game_name, tl=tag_line: self.player_selected.emit(gn, tl)
            )

    def enterEvent(self, event):
        self.setIcon(self.hover_icon)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.setIcon(self.normal_icon)
        super().leaveEvent(event)
