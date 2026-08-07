"""Chemins vers les ressources locales de l'application (logo, icônes UI)."""
from pathlib import Path

RESOURCES_DIR = Path(__file__).resolve().parent.parent / "resources"
GIF_PATH = RESOURCES_DIR / "giphy.gif"
LOGO_PATH = RESOURCES_DIR / "logo" / "Prupru_logo_PP_Noframe.png"
TITLE_LOGO_PATH = RESOURCES_DIR / "logo" / "Prupru_logo_Text_NoFrame.png"
BURGER_MENU_PATH = RESOURCES_DIR / "menu-bar.png"
BURGER_MENU_HOVER_PATH = RESOURCES_DIR / "menu-bar-hover.png"
STYLE_PATH = RESOURCES_DIR / "style.css"