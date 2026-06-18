from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_current_user
from app.models import User

router = APIRouter(prefix="/api/users", tags=["users"])


@router.get("/me")
async def get_my_profile(
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict:
    return {
        "result": True,
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "followers": [],
            "following": [],
        },
    }
