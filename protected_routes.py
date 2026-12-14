from fastapi import APIRouter, Depends

from auth_dependencies import get_required_access_token


public_router = APIRouter(prefix="/public", tags=["Public"])
protected_router = APIRouter(prefix="/protected", tags=["Protected"])


@public_router.get("/info")
def public_info():
    return {"message": "Welcome stranger! This info is public."}


@protected_router.get("/profile")
def profile(token: str = Depends(get_required_access_token)):
    return {"message": "Access token received"}
