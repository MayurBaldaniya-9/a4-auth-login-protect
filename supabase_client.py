import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import Client, create_client


PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env")

_client: Client | None = None


def initialize_supabase_client() -> Client:
    global _client

    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    if not url or not key or "your-project" in url or "your-supabase" in key:
        raise RuntimeError(
            "Set SUPABASE_URL and SUPABASE_KEY in week4/.env using your Supabase project credentials."
        )

    _client = create_client(url, key)
    return _client


def get_supabase_client() -> Client:
    if _client is None:
        raise RuntimeError("The Supabase client has not been initialized.")
    return _client
