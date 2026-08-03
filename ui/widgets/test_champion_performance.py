"""Point d'entrée de l'application."""
import sys

from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout


from ui.style import apply_stylesheet
from db.queries import get_random_player, get_champion_performance_sr
from ui.widgets.champion_performance import ChampionPerformance


def main() -> None:
    app = QApplication(sys.argv)
    apply_stylesheet(app, "resources/style.css")

    player = get_random_player()
    data = get_champion_performance_sr(player["puuid"])

    window = QWidget()
    window.setStyleSheet("background-color: #0e1015;")
    layout = QVBoxLayout(window)
    layout.addWidget(ChampionPerformance(data))
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()