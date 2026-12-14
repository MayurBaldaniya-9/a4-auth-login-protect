from fastapi import APIRouter, Depends

from auth_dependencies import get_current_user


public_router = APIRouter(prefix="/public", tags=["Public"])
protected_router = APIRouter(prefix="/protected", tags=["Protected"])


@public_router.get("/info")
def public_info():
    return {"message": "Welcome stranger! This info is public."}


@protected_router.get("/profile")
def profile(user: dict = Depends(get_current_user)):
    return {
        "id": user.get("id"),
        "email": user.get("email"),
        "created_at": user.get("created_at"),
    }


@protected_router.get("/dashboard")
def dashboard(user: dict = Depends(get_current_user)):
    return {"message": "Welcome to your dashboard", "user_id": user.get("id")}
