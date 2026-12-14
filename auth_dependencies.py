from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from supabase_auth.errors import AuthError

from models import public_user_data
from supabase_client import get_supabase_client


bearer_scheme = HTTPBearer(auto_error=False)


def get_required_access_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> str:
    if credentials is None or not credentials.credentials:
        raise HTTPException(status_code=401, detail="Access token required")
    return credentials.credentials


def get_current_user(token: str = Depends(get_required_access_token)) -> dict:
    try:
        response = get_supabase_client().auth.get_user(token)
    except AuthError as error:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
        ) from error

    user = response.user if response is not None else None
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return public_user_data(user)
