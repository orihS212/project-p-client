from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PySide6.QtCore import Qt, Signal

from constants.cdn import CDragon
from services.image_loader import ImageLoader
from ui.pixmap import circular_pixmap
from ui.widgets.player_selector_button import PlayerSelectorButton


class Summoner(QWidget):
    player_selected = Signal(str, str)

    def __init__(self, data: dict, players):
        super().__init__()
        _layout = QHBoxLayout(self)
        _layout.setContentsMargins(0, 0, 0, 0)
        _layout.setSpacing(6)

        game_name = data.get("gameName", "")
        tag_line = data.get("tagLine", "")
        profile_icon_id = data.get("profileIconId", 0)

        self.lbl_profile_icon = QLabel()
        self.lbl_profile_icon.setObjectName("ProfileIcon")
        self.lbl_profile_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_profile_icon.setFixedSize(70, 70)

        _layout.addWidget(self.lbl_profile_icon)
        ImageLoader().load(
            f"{CDragon.PROFILE_ICONS}/{profile_icon_id}.jpg",
            lambda pm, lbl=self.lbl_profile_icon: lbl.setPixmap(circular_pixmap(pm, 70))
        )

        summoner_level = data.get("summonerLevel", "0")
        self.lbl_level_badge = QLabel(str(summoner_level), self.lbl_profile_icon)
        self.lbl_level_badge.setObjectName("LevelBadge")
        self.lbl_level_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_level_badge.adjustSize()

        x = (self.lbl_profile_icon.width() - self.lbl_level_badge.width()) // 2
        y = self.lbl_profile_icon.height() - self.lbl_level_badge.height() // 2 - 5

        self.lbl_level_badge.move(x, y)
        self.lbl_level_badge.raise_()

        _layout.addSpacing(10)

        lbl_summoner_name = QLabel(f"{game_name}")
        lbl_summoner_name.setObjectName("LabelSummonerName")
        lbl_summoner_name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        _layout.addWidget(lbl_summoner_name)

        lbl_summoner_tag_line = QLabel(f"#{tag_line}")
        lbl_summoner_tag_line.setObjectName("LabelTagLine")
        lbl_summoner_tag_line.setAlignment(Qt.AlignmentFlag.AlignCenter)
        _layout.addWidget(lbl_summoner_tag_line)

        anchor_width = lbl_summoner_name.sizeHint().width() + lbl_summoner_tag_line.sizeHint().width()
        tbtn_summoner_select = PlayerSelectorButton(players, anchor_width)
        tbtn_summoner_select.setObjectName("SummonerSelect")
        tbtn_summoner_select.player_selected.connect(self.player_selected)
        _layout.addWidget(tbtn_summoner_select)

        _layout.addStretch(1)
