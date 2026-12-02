"""Client de l'API REST Supabase (PostgREST), authentifié avec la clé publique anon."""
from postgrest import SyncPostgrestClient

from config import SUPABASE_ANON_KEY, SUPABASE_URL

CLIENT = SyncPostgrestClient(
    f"{SUPABASE_URL}/rest/v1",
    headers={
        "Accept": "application/json",
        "Content-Type": "application/json",
        "apikey": SUPABASE_ANON_KEY,
    },
    timeout=10,
)
