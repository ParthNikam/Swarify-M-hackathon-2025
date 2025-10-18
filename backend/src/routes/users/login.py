from routes.router import router, pb
from fastapi import HTTPException
from pydantic import BaseModel


class LoginModel(BaseModel):
    email: str
    password: str


@router.post("/users/login")
async def login_user(login: LoginModel):
    try:
        auth_data = pb.collection("users").auth_with_password(
            login.email, login.password
        )
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    # auth_data contains: token, model, etc.
    return {
        "token": auth_data.token,
        "user": {
            "id": auth_data.record.id,
            "email": auth_data.record.email,
            "name": auth_data.record.name,
        },
    }
