"""Miroir en lecture seule du schéma du collector."""
from sqlalchemy import MetaData

from db.engine import ENGINE

METADATA = MetaData()
METADATA.reflect(bind=ENGINE, only=[
    "players",
    "players_ranks",
    "all_matches_id",
    "summoner_rift",
    "aram",
    "arena",
    "summoner_spells",
    "runes_reforged",
    "arena_augments",
])

players_table = METADATA.tables["players"]
players_ranks_table = METADATA.tables["players_ranks"]
match_table = METADATA.tables["all_matches_id"]
summoner_rift_table = METADATA.tables["summoner_rift"]
aram_table = METADATA.tables["aram"]
arena_table = METADATA.tables["arena"]
summoner_spells_table = METADATA.tables["summoner_spells"]
runes_reforged_table = METADATA.tables["runes_reforged"]
augments_table = METADATA.tables["arena_augments"]
