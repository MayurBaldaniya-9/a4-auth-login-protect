from pydantic import BaseModel


class Credentials(BaseModel):
    email: str = ""
    password: str = ""


def public_user_data(user):
    if user is None:
        return None
    if hasattr(user, "model_dump"):
        return user.model_dump(mode="json")
    return user
