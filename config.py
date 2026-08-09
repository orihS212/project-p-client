"""Configuration du client, chargée depuis les variables d'environnement."""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv


if getattr(sys, "frozen", False):
    # App packagée (PyInstaller) : le dossier de l'exe, pas celui du module
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    # Développement : dossier du fichier config.py
    BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

DATABASE_URL: str = os.environ.get("DATABASE_URL")
CACHE_DIR: Path = Path.home() / ".projetp" / "cache" / "images"
