"""Récupère la version courante du jeu (patch Data Dragon), en cache mémoire."""
import requests
from constants.cdn import DDragon

_cached_version: str | None = None


def get_latest_version() -> str:
    global _cached_version
    if _cached_version is None:
        response = requests.get(DDragon.VERSIONS, timeout=5)
        response.raise_for_status()
        _cached_version = response.json()[0]
    return _cached_version


def champion_icon(champion_name: str) -> str:
    _fiddlesticks_fix = {"FiddleSticks": "Fiddlesticks"}
    champion_name = _fiddlesticks_fix.get(champion_name, champion_name)
    version = get_latest_version()
    return f"{DDragon.BASE}/cdn/{version}/img/champion/{champion_name}.png"

def item_icon(item_id: str) -> str:
    version = get_latest_version()
    return f"{DDragon.BASE}/cdn/{version}/img/item/{item_id}.png"

def profile_icon(icon_id: str) -> str:
    version = get_latest_version()
    return f"{DDragon.BASE}/cdn/{version}/img/profileicon/.png"
