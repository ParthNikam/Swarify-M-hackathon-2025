# from routes.users.auth import get_current_user
from routes.router import router, pb
from fastapi import Depends, HTTPException


@router.get("/users/{user_id}")
async def get_user(user_id: str):
    try:
        user = pb.collection("users").get_one(user_id)

    except Exception:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "created": user.created,
        "updated": user.updated,
        "verified": user.verified,
    }
