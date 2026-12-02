"""Requêtes de lecture utilisées par l'UI."""
import threading

from sqlalchemy import select, func, cast, Numeric, Integer
import requests

from constants.cdn import CDragon
from db.engine import ENGINE
from db.models import (
    players_table, summoner_rift_table, aram_table, arena_table, match_table,
    summoner_spells_table, runes_reforged_table, augments_table, players_ranks_table
)

PARTICIPANTS_TABLES = [summoner_rift_table, aram_table, arena_table]
_queues_index: dict[int, dict] = {}
_queues_lock = threading.Lock()
_icons: dict[str, dict[int, str]] = {}
_icons_lock = threading.Lock()


def get_random_player() -> dict:
    """Retourne un joueur de la table 'players' de manière aléatoire."""
    with ENGINE.connect() as conn:
        row = conn.execute(
            select(players_table).order_by(func.random()).limit(1)
        ).mappings().fetchone()
    return dict(row) if row else {}

def get_player(game_name: str, tag_line: str) -> dict | None:
    """Retourne les données d'un joueur à partir de son identifiant Riot (gameName#tagLine)."""
    with ENGINE.connect() as conn:
        row = conn.execute(
            select(players_table).where(
                players_table.c.gameName == game_name,
                players_table.c.tagLine == tag_line,
            )
        ).mappings().first()
    return dict(row) if row else None

def get_all_players() -> list[dict]:
    """Retourne tous les joueurs de la table 'players'."""
    with ENGINE.connect() as conn:
        rows = conn.execute(
            select(players_table)
        ).mappings().fetchall()
    return [dict(r) for r in rows]

def get_match_history(puuid: str, limit: int) -> list[dict]:
    """Retourne les données des N derniers matchs d'un joueur, toutes tables confondues."""
    results = []
    for table in PARTICIPANTS_TABLES:
        with ENGINE.connect() as conn:
            rows = conn.execute(
                select(match_table, table)
                .join(match_table, table.c.matchId == match_table.c.matchId)
                .where(table.c.puuid == puuid)
                .order_by(match_table.c.gameCreation.desc())
                .limit(limit)
            ).mappings().fetchall()
            results.extend([dict(r) for r in rows])

    results.sort(key=lambda r: r["gameCreation"], reverse=True)
    return results[:limit]

def get_match_participants(match_id: str, queue_id: int) -> list[dict]:
    """Retourne les données des joueurs d'un match en fonction du type de partie."""
    if queue_id == 1700:
        with ENGINE.connect() as conn:
            rows = conn.execute(
                select(
                    arena_table.c.championName,
                    arena_table.c.championId,
                    arena_table.c.playerSubteamId,
                    arena_table.c.placement,
                    arena_table.c.riotIdGameName.label("displayName"),
                )
                .where(arena_table.c.matchId == match_id)
                .order_by(arena_table.c.placement, arena_table.c.playerSubteamId)
            ).mappings().fetchall()
        return [dict(r) for r in rows]

    for table in PARTICIPANTS_TABLES:
        with ENGINE.connect() as conn:
            rows = conn.execute(
                select(
                    table.c.puuid,
                    table.c.championName,
                    table.c.championId,
                    table.c.teamId,
                    table.c.teamPosition,
                    table.c.riotIdGameName.label("displayName"),
                )
                .where(table.c.matchId == match_id)
            ).mappings().all()
        if rows:
            return [dict(r) for r in rows]

    return []

def preload_icons() -> None:
    """Charge en mémoire, une seule fois, les URLs des icônes (sorts, runes, augments)."""
    with _icons_lock:
        if _icons:
            return
        with ENGINE.connect() as conn:
            for kind, id_col, url_col in (
                ("spells", summoner_spells_table.c.id, summoner_spells_table.c.icon_url),
                ("runes", runes_reforged_table.c.id, runes_reforged_table.c.icon_url),
                ("augments", augments_table.c.id, augments_table.c.icon_large_url),
            ):
                _icons[kind] = dict(conn.execute(select(id_col, url_col)).all())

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

def get_sr_champion_winrate(puuid: str, champion_name: str) -> dict:
    """Retourne le taux de victoire d'un joueur avec un champion."""
    with ENGINE.connect() as conn:
        row = conn.execute(
            select(
                func.count().label("total"),
                func.sum(cast(summoner_rift_table.c.win, Integer)).label("wins"),
            )
            .where(
                summoner_rift_table.c.puuid == puuid,
                summoner_rift_table.c.championName == champion_name,
            )
        ).mappings().first()

    total = row["total"] or 0
    wins = row["wins"] or 0

    return {
        "total": total,
        "wins": wins,
        "losses": total - wins,
        "winrate": round(wins / total * 100, 1) if total else 0.0,
    }

def get_champion_performance_sr(puuid: str, nbr_champions: int = 3) -> list[dict]:
    """Retourne les stats agrégées d'un joueur par champion en Summoner's Rift."""
    with ENGINE.connect() as conn:
        rows = conn.execute(
            select(
                summoner_rift_table.c.championName,
                func.count().label("games"),
                func.sum(cast(summoner_rift_table.c.win, Integer)).label("wins"),
                func.round(cast(func.avg(summoner_rift_table.c.kills), Numeric), 1).label("avg_kills"),
                func.round(cast(func.avg(summoner_rift_table.c.deaths), Numeric), 1).label("avg_deaths"),
                func.round(cast(func.avg(summoner_rift_table.c.assists), Numeric), 1).label("avg_assists"),
                func.round(cast(func.avg(summoner_rift_table.c.kda), Numeric), 2).label("avg_kda"),
                func.round(cast(func.avg(summoner_rift_table.c.totalDamageDealtToChampions), Numeric), 0).label("avg_damage"),
            )
            .where(summoner_rift_table.c.puuid == puuid)
            .group_by(summoner_rift_table.c.championName)
            .order_by(func.count().desc())
            .limit(nbr_champions)
        ).mappings().fetchall()
    return [dict(r) for r in rows]

def get_player_ranks(puuid: str) -> dict[str, int]:
    """Retourne les rangs d'un joueur."""
    with ENGINE.connect() as conn:
        rows = conn.execute(
            select(players_ranks_table).where(players_ranks_table.c.puuid == puuid)
        ).mappings().fetchall()
    return {row["queueType"]:dict(row) for row in rows}

if __name__ == "__main__":
    test = get_player_ranks("2TECz2BQkcrY_zDXJkVACqdovbfR7LigIcoxD25OJP-Uf01wU2uvcvjc4UepgPCxu4wL3fFByYA6Kw")
    print(test)
