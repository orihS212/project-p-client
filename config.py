"""Configuration du client, chargée depuis les variables d'environnement."""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv


if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys._MEIPASS)
else:
    BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

SUPABASE_URL: str = os.environ.get("SUPABASE_URL")
SUPABASE_ANON_KEY: str = os.environ.get("SUPABASE_ANON_KEY")
CACHE_DIR: Path = Path.home() / ".projetp" / "cache" / "images"
