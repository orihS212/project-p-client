from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGridLayout, QProgressBar
from PySide6.QtCore import Qt

from services.image_loader import ImageLoader

RANK_EMBLEM_URL = (
    "https://raw.communitydragon.org/latest/plugins/rcp-fe-lol-static-assets/global/default/ranked-emblem"
)


class RankedSolo(QWidget):
    def __init__(self, data: dict):
        super().__init__()
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(10, 0, 10, 0)
        self._layout.setSpacing(0)

        if not data:
            self._layout.addWidget(QLabel("Non classé"))
            return

        roman = {"I": 1, "II": 2, "III": 3, "IV": 4}

        tier = data.get("tier", "")
        rank = data.get("rank", "")
        lps = data.get("leaguePoints", "")
        wins = data.get("wins", 0)
        losses = data.get("losses", 0)

        lbl_solo = QLabel("Ranked Solo")
        lbl_solo.setObjectName("lbl_solo")
        self._layout.addWidget(lbl_solo)

        grid_layout = QGridLayout()
        grid_layout.setContentsMargins(0, 0, 0, 0)
        grid_layout.setSpacing(0)
        self._layout.addLayout(grid_layout)

        rank_icon_label = QLabel()
        rank_icon_label.setObjectName("SoloQRankIcon")
        grid_layout.addWidget(rank_icon_label, 0, 0, 4, 1)

        icon_url = f"{RANK_EMBLEM_URL}/emblem-{tier.lower()}.png"
        ImageLoader().load(icon_url, lambda pixmap, lbl=rank_icon_label: lbl.setPixmap(
            pixmap.scaled(75, 75, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        ))

        lbl_rank = QLabel(f"{tier.capitalize()} {roman.get(rank, '')}")
        lbl_rank.setObjectName("lbl_rank")
        grid_layout.addWidget(lbl_rank, 0, 1)

        grid_layout.setColumnStretch(1, 1)

        lbl_lps = QLabel(f"{lps} LP")
        lbl_lps.setObjectName("lbl_lps")
        lbl_lps.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        grid_layout.addWidget(lbl_lps, 0, 2)

        progress_bar = QProgressBar()
        progress_bar.setObjectName("LPProgressBar")
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(100)
        progress_bar.setValue(lps)
        progress_bar.setTextVisible(False)
        grid_layout.addWidget(progress_bar, 1, 1, 1, 2)

        winrate = wins / (wins + losses) * 100 if (wins + losses) > 0 else 0
        lbl_wr = QLabel(f"{winrate:.1f}% WR")
        lbl_wr.setObjectName("WinrateSoloQ")
        grid_layout.addWidget(lbl_wr, 2, 1)

        lbl_wins_losses = QLabel(f"{wins}W - {losses}L")
        lbl_wins_losses.setObjectName("RankedWL")
        grid_layout.addWidget(lbl_wins_losses, 2, 2)
