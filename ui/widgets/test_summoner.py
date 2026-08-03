import sys
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout

from ui.style import apply_stylesheet
from db.queries import get_random_player, get_player_ranks
from ui.widgets.ranked_solo import RankedSolo


def main():
    app = QApplication(sys.argv)
    apply_stylesheet(app, "resources/style.css")

    player = get_random_player()
    ranks = get_player_ranks(player["puuid"])
    solo = ranks.get("RANKED_SOLO_5x5")
    print(solo)  # vérifie ce qu'on obtient avant l'affichage

    window = QWidget()
    window.setStyleSheet("background-color: #0e1015;")
    layout = QVBoxLayout(window)
    layout.addWidget(RankedSolo(solo))
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()