"""
Test pour le match_card
Ce qui est intéressant est le comportement visuel de la fenêtre de l'app avec la bordure,
c'est le comportement que je souhaite appliquer sur l'app finale.
"""

import sys
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QScrollArea

from ui.style import apply_stylesheet
from db.queries import get_random_player, get_match_history
from ui.widgets.match_card import MatchCard


def main():
    app = QApplication(sys.argv)
    apply_stylesheet(app, "resources/style.css")

    player = get_random_player()
    matches = get_match_history(player["puuid"], limit=5)
    print(f"{player['gameName']}#{player['tagLine']} — {len(matches)} match(s) trouvé(s)")

    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setStyleSheet("background-color: #0e1015; border: none;")

    container = QWidget()
    container.setStyleSheet("background-color: #0e1015;")
    layout = QVBoxLayout(container)
    layout.setSpacing(10)

    if not matches:
        print("Aucun match pour ce joueur — relance le script pour retomber sur quelqu'un d'autre.")

    for match_data in matches:
        layout.addWidget(MatchCard(match_data))

    layout.addStretch()
    scroll.setWidget(container)
    scroll.resize(850, 700)
    scroll.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()