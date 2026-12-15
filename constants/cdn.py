class DDragon:
    BASE = "https://ddragon.leagueoflegends.com"

    VERSIONS = f"{BASE}/api/versions.json"


class CDragon:
    BASE = "https://raw.communitydragon.org/latest"

    # Icône des invocateurs via identifiant numérique
    PROFILE_ICONS = f"{BASE}/plugins/rcp-be-lol-game-data/global/default/v1/profile-icons"

    # Beaucoup d'icônes, dont les emblèmes de rangs ("challenger.png" par ex)
    RANKED_EMBLEMS = f"{BASE}/plugins/rcp-fe-lol-shared-components/global/default/"

    # JSON des queues pour match avec un identifiant
    QUEUES_URL = f"{BASE}/plugins/rcp-be-lol-game-data/global/default/v1/queues.json"
