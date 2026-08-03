"""Configuration du client, chargée depuis les variables d'environnement."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL: str = os.environ.get("DATABASE_URL")
CACHE_DIR: Path = Path.home() / ".projetp" / "cache" / "images"
