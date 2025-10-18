from routes.router import router, pb
from fastapi import HTTPException
from pydantic import BaseModel


class RegisterUser(BaseModel):
    email: str
    password: str
    passwordConfirm: str
    name: str


@router.post("/users/register")
async def register_user(reg: RegisterUser):
    try:
        new_user = pb.collection("users").create(
            {
                "email": reg.email,
                "password": reg.password,
                "passwordConfirm": reg.passwordConfirm,
                "name": reg.name,
            }
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


    return {
        "message": "Successful"
    }
