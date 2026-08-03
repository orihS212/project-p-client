class DDragon:
    BASE = "https://ddragon.leagueoflegends.com"

    VERSIONS = f"{BASE}/api/versions.json"

    # champion_icon = fonction dans services.ddragon.py

class CDragon:
    BASE = "https://raw.communitydragon.org/latest"

    # Icône des champions via identifiant numérique (NE PAS UTILISER)
    CHAMPION_ICONS_FULL = "https://raw.communitydragon.org/latest/plugins/rcp-be-lol-game-data/global/default/v1/champion-icons"

    # Icône des invocateurs via identifiant numérique (À UTILISER)
    PROFILE_ICONS_FULL = "https://raw.communitydragon.org/latest/plugins/rcp-be-lol-game-data/global/default/v1/profile-icons/"
    PROFILE_ICONS = f"{BASE}/plugins/rcp-be-lol-game-data/global/default/v1/profile-icons"

    # Beaucoup d'icônes, dont les emblèmes de rangs ("challenger.png" par ex) (À UTILISER)
    RANKED_EMBLEMS_FULL = "https://raw.communitydragon.org/latest/plugins/rcp-fe-lol-shared-components/global/default/"
    RANKED_EMBLEMS = f"{BASE}/plugins/rcp-fe-lol-shared-components/global/default/"

    # JSON des queues pour match avec un identifiant
    QUEUES_URL_FULL = "https://raw.communitydragon.org/latest/plugins/rcp-be-lol-game-data/global/default/v1/queues.json"
    QUEUES_URL = f"{BASE}/plugins/rcp-be-lol-game-data/global/default/v1/queues.json"

