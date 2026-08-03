from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel
from PySide6.QtCore import Qt, Signal

from constants.cdn import CDragon
from services.ddragon import profile_icon
from services.image_loader import ImageLoader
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
        ImageLoader().load(f"{CDragon.PROFILE_ICONS}/{profile_icon_id}.jpg", lambda pm, lbl=self.lbl_profile_icon: lbl.setPixmap(
            pm.scaled(70, 70, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        ))
        self.lbl_profile_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        _layout.addWidget(self.lbl_profile_icon)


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

    def _on_icon_loaded(self, pixmap):
        self.lbl_profile_icon.setPixmap(pixmap.scaled(
            70, 70, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
        ))