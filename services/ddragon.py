"""Récupère la version courante du jeu (patch Data Dragon), en cache mémoire."""
import requests

DDRAGON_VERSIONS_URL = "https://ddragon.leagueoflegends.com/api/versions.json"
_cached_version: str | None = None


def get_latest_version() -> str:
    global _cached_version
    if _cached_version is None:
        response = requests.get(DDRAGON_VERSIONS_URL, timeout=5)
        response.raise_for_status()
        _cached_version = response.json()[0]
    return _cached_version
