import httpx
from fastapi import APIRouter, Depends, HTTPException, Response
from supabase_auth.errors import AuthError

from auth_dependencies import get_current_user, get_required_access_token
from auth_service import sign_out_access_token
from models import Credentials, public_user_data
from supabase_client import get_supabase_client


router = APIRouter(prefix="/auth", tags=["Authentication"])


def validate_credentials(credentials: Credentials):
    if not credentials.email.strip() or not credentials.password:
        raise HTTPException(
            status_code=400,
            detail="Email and password are required",
        )


@router.post("/signup", status_code=201)
def sign_up(credentials: Credentials):
    validate_credentials(credentials)
    try:
        response = get_supabase_client().auth.sign_up(
            {
                "email": credentials.email,
                "password": credentials.password,
            }
        )
    except AuthError as error:
        raise HTTPException(
            status_code=400,
            detail="Unable to create account",
        ) from error
    return public_user_data(response.user)


@router.post("/login")
def log_in(credentials: Credentials):
    validate_credentials(credentials)
    try:
        response = get_supabase_client().auth.sign_in_with_password(
            {
                "email": credentials.email,
                "password": credentials.password,
            }
        )
    except AuthError as error:
        raise HTTPException(
            status_code=401,
            detail="Invalid login credentials",
        ) from error

    if response.session is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid login credentials",
        )

    return {
        "access_token": response.session.access_token,
        "refresh_token": response.session.refresh_token,
        "user": public_user_data(response.user),
    }


@router.post("/logout", status_code=204)
def log_out(
    token: str = Depends(get_required_access_token),
    user: dict = Depends(get_current_user),
):
    try:
        sign_out_access_token(token)
    except httpx.HTTPStatusError as error:
        if error.response.status_code == 401:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired token",
            ) from error
        raise HTTPException(
            status_code=502,
            detail="Supabase logout failed",
        ) from error
    except httpx.RequestError as error:
        raise HTTPException(
            status_code=502,
            detail="Supabase logout service unavailable",
        ) from error
    return Response(status_code=204)
