from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGridLayout
from PySide6.QtCore import Qt

from services.ddragon import champion_icon
from services.image_loader import ImageLoader


class ChampionPerformance(QWidget):
    def __init__(self, data: list[dict] = None):
        super().__init__()
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(0)

        for champ_data in data:
            row = self._make_row(champ_data)
            self._layout.addWidget(row)

        self._layout.addStretch()

    def _make_row(self, data: dict) -> QWidget:
        row = QWidget()
        row.setObjectName("ChampionPerformance")
        grid_layout = QGridLayout(row)

        champion_name = data["championName"]

        icon_label = QLabel()
        icon_label.setObjectName("ChampPerfIcon")
        grid_layout.addWidget(icon_label, 0, 0, 2, 1)

        ImageLoader().load(champion_icon(champion_name), lambda pixmap, lbl=icon_label: lbl.setPixmap(
            pixmap.scaled(32, 32, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        ))

        lbl_champion_name = QLabel(champion_name)
        lbl_champion_name.setObjectName("ChampionName")
        grid_layout.addWidget(lbl_champion_name, 0, 1)

        lbl_avg_kda = QLabel(f"{data['avg_kda']:.2f} KDA")
        lbl_avg_kda.setObjectName("AverageKDA")
        grid_layout.addWidget(lbl_avg_kda, 1, 1)

        grid_layout.setColumnStretch(1, 1)

        winrate = data["wins"] / data["games"] * 100 if data["games"] else 0
        lbl_wr = QLabel(f"{winrate:.1f}% WR")
        lbl_wr.setObjectName("WinrateNegative" if winrate < 50 else "WinratePositive")
        lbl_wr.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        grid_layout.addWidget(lbl_wr, 0, 2)

        losses = data["games"] - data["wins"]
        lbl_wins_losses = QLabel(f"{data['wins']}W - {losses}L")
        lbl_wins_losses.setObjectName("ChampionsWL")
        lbl_wins_losses.setAlignment(Qt.AlignmentFlag.AlignRight)
        grid_layout.addWidget(lbl_wins_losses, 1, 2)

        return row
