"""Requêtes de lecture utilisées par l'UI, via l'API REST Supabase."""
import random
import threading

import requests

from constants.cdn import CDragon
from db.client import CLIENT

PARTICIPANTS_TABLES = ["summoner_rift", "aram", "arena"]
ARENA_QUEUE_ID = 1700

_queues_index: dict[int, dict] = {}
_queues_lock = threading.Lock()
_icons: dict[str, dict[int, str]] = {}
_icons_lock = threading.Lock()


def get_all_players() -> list[dict]:
    """Retourne tous les joueurs de la table 'players'."""
    return CLIENT.from_("players").select("*").execute().data

def get_random_player() -> dict:
    """Retourne un joueur de la table 'players' de manière aléatoire."""
    players = get_all_players()
    return random.choice(players) if players else {}

def get_player(game_name: str, tag_line: str) -> dict | None:
    """Retourne les données d'un joueur à partir de son identifiant Riot (gameName#tagLine)."""
    rows = (
        CLIENT.from_("players").select("*")
        .eq("gameName", game_name)
        .eq("tagLine", tag_line)
        .limit(1)
        .execute().data
    )
    return rows[0] if rows else None

def get_match_history(puuid: str, limit: int) -> list[dict]:
    """Retourne les données des N derniers matchs d'un joueur, toutes tables confondues."""
    return CLIENT.rpc("get_match_history", {"p_puuid": puuid, "p_limit": limit}).execute().data

def get_match_participants(match_id: str, queue_id: int) -> list[dict]:
    """Retourne les données des joueurs d'un match en fonction du type de partie."""
    if queue_id == ARENA_QUEUE_ID:
        return (
            CLIENT.from_("arena")
            .select("championName,championId,playerSubteamId,placement,displayName:riotIdGameName")
            .eq("matchId", match_id)
            .order("placement")
            .order("playerSubteamId")
            .execute().data
        )

    for table in PARTICIPANTS_TABLES:
        rows = (
            CLIENT.from_(table)
            .select("puuid,championName,championId,teamId,teamPosition,displayName:riotIdGameName")
            .eq("matchId", match_id)
            .execute().data
        )
        if rows:
            return rows

    return []

def preload_icons() -> None:
    """Charge en mémoire, une seule fois, les URLs des icônes (sorts, runes, augments)."""
    with _icons_lock:
        if _icons:
            return
        for kind, table, url_col in (
            ("spells", "summoner_spells", "icon_url"),
            ("runes", "runes_reforged", "icon_url"),
            ("augments", "arena_augments", "icon_large_url"),
        ):
            rows = CLIENT.from_(table).select(f"id,{url_col}").execute().data
            _icons[kind] = {row["id"]: row[url_col] for row in rows}

def _get_icon(kind: str, icon_id: int) -> str:
    preload_icons()
    return _icons[kind].get(icon_id) or ""

def get_summoner_spell_icon(summoner_spell_id: int) -> str:
    """Retourne l'URL du sort d'invocateur correspondant à l'ID fourni."""
    return _get_icon("spells", summoner_spell_id)

def get_rune_icon(rune_id: int) -> str:
    """Retourne l'URL de l'icône de la rune correspondant à l'ID fourni."""
    return _get_icon("runes", rune_id)

def get_augment_icon(augment_id: int) -> str:
    """Retourne l'URL de l'icône (large) de l'augment correspondant à l'ID fourni."""
    return _get_icon("augments", augment_id)

def preload_queues() -> None:
    """Charge et met en cache mémoire, une seule fois, l'index des queues depuis CDragon."""
    global _queues_index
    with _queues_lock:
        if _queues_index:
            return
        response = requests.get(CDragon.QUEUES_URL, timeout=10)
        response.raise_for_status()
        _queues_index = {d["id"]: d for d in response.json()}

def get_mode_from_queue(queue_id: int) -> str | None:
    """Retourne le nom du mode correspondant à l'ID fourni."""
    preload_queues()
    queue = _queues_index.get(queue_id)
    return queue.get("name") if queue else None

def get_champion_performance_sr(puuid: str, nbr_champions: int = 3) -> list[dict]:
    """Retourne les stats agrégées d'un joueur par champion en Summoner's Rift."""
    return CLIENT.rpc(
        "get_champion_performance_sr", {"p_puuid": puuid, "p_limit": nbr_champions}
    ).execute().data

def get_player_ranks(puuid: str) -> dict[str, dict]:
    """Retourne les rangs d'un joueur, indexés par type de file."""
    rows = CLIENT.from_("players_ranks").select("*").eq("puuid", puuid).execute().data
    return {row["queueType"]: row for row in rows}
