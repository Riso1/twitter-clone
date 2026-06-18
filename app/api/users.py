from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.dependencies import get_current_user
from app.models import Follow, User

router = APIRouter(prefix="/api/users", tags=["users"])


async def build_user_profile(user: User, session: AsyncSession) -> dict:
    followers_result = await session.execute(
        select(User)
        .join(Follow, Follow.follower_id == User.id)
        .where(Follow.following_id == user.id)
    )
    followers = followers_result.scalars().all()

    following_result = await session.execute(
        select(User)
        .join(Follow, Follow.following_id == User.id)
        .where(Follow.follower_id == user.id)
    )
    following = following_result.scalars().all()

    return {
        "id": user.id,
        "name": user.name,
        "followers": [
            {"id": follower.id, "name": follower.name}
            for follower in followers
        ],
        "following": [
            {"id": followed.id, "name": followed.name}
            for followed in following
        ],
    }


@router.get("/me")
async def get_my_profile(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    return {
        "result": True,
        "user": await build_user_profile(current_user, session),
    }


@router.get("/{user_id}")
async def get_user_profile(
    user_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "result": False,
                "error_type": "NotFound",
                "error_message": "User not found",
            },
        )

    return {
        "result": True,
        "user": await build_user_profile(user, session),
    }


@router.post("/{user_id}/follow")
async def follow_user(
    user_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    if current_user.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "result": False,
                "error_type": "BadRequest",
                "error_message": "User cannot follow himself",
            },
        )

    user_result = await session.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "result": False,
                "error_type": "NotFound",
                "error_message": "User not found",
            },
        )

    follow_result = await session.execute(
        select(Follow).where(
            Follow.follower_id == current_user.id,
            Follow.following_id == user_id,
        )
    )
    existing_follow = follow_result.scalar_one_or_none()

    if existing_follow is None:
        session.add(
            Follow(
                follower_id=current_user.id,
                following_id=user_id,
            )
        )
        await session.commit()

    return {"result": True}


@router.delete("/{user_id}/follow")
async def unfollow_user(
    user_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    await session.execute(
        delete(Follow).where(
            Follow.follower_id == current_user.id,
            Follow.following_id == user_id,
        )
    )
    await session.commit()

    return {"result": True}
