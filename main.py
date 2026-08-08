"""Point d'entrée de l'application."""
import sys

from PySide6.QtWidgets import QApplication

from constants.paths import STYLE_PATH
from ui.mainwindow import MainWindow
from ui.style import apply_stylesheet


def main() -> None:
    app = QApplication(sys.argv)
    apply_stylesheet(app, str(STYLE_PATH))

    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
