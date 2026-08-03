"""Point d'entrée de l'application."""
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt

from ui.style import apply_stylesheet
from ui.widgets.titlebar import Titlebar
from ui.widgets.scrollbar import AutoHideScrollBar  # noqa: F401 -- validé au chargement, utilisé plus tard

RESOURCES_DIR = Path(__file__).resolve().parent / "resources"
STYLE_PATH = RESOURCES_DIR / "style.css"
LOGO_PATH = RESOURCES_DIR / "logo" / "Prupru_logo_PP_Noframe.png"
TITLE_LOGO_PATH = RESOURCES_DIR / "logo" / "Prupru_logo_Text_NoFrame.png"
BURGER_MENU_PATH = RESOURCES_DIR / "menu-bar.png"
BURGER_MENU_HOVER_PATH = RESOURCES_DIR / "menu-bar-hover.png"


def main() -> None:
    app = QApplication(sys.argv)
    apply_stylesheet(app, str(STYLE_PATH))

    from PySide6.QtWidgets import QMainWindow
    window = QMainWindow()
    window.setWindowFlags(Qt.FramelessWindowHint)
    window.setWindowIcon(QIcon(str(LOGO_PATH)))
    window.setMinimumSize(1100, 600)

    titlebar = Titlebar(window, str(TITLE_LOGO_PATH))
    window.setMenuWidget(titlebar)  # ou intègre-le dans un layout central, à ajuster ensuite

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()