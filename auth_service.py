import httpx

from supabase_client import get_supabase_config


def sign_out_access_token(access_token: str) -> None:
    url, key = get_supabase_config()
    response = httpx.post(
        f"{url}/auth/v1/logout",
        headers={
            "apikey": key,
            "Authorization": f"Bearer {access_token}",
        },
        timeout=10.0,
    )
    response.raise_for_status()
