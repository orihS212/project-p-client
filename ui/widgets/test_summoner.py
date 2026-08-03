import sys
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout

from ui.style import apply_stylesheet
from db.queries import get_random_player, get_all_players
from ui.widgets.summoner import Summoner


def main():
    app = QApplication(sys.argv)
    apply_stylesheet(app, "resources/style.css")

    player = get_random_player()
    players = get_all_players()

    window = QWidget()
    window.setStyleSheet("background-color: #0e1015;")
    layout = QVBoxLayout(window)
    layout.addWidget(Summoner(player, players))
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()