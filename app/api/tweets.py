from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.dependencies import get_current_user
from app.models import Tweet, User
from app.schemas.tweet import TweetCreate

router = APIRouter(prefix="/api/tweets", tags=["tweets"])


@router.post("")
async def create_tweet(
    tweet_data: TweetCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    tweet = Tweet(
        content=tweet_data.tweet_data,
        author_id=current_user.id,
    )

    session.add(tweet)
    await session.commit()
    await session.refresh(tweet)

    return {
        "result": True,
        "tweet_id": tweet.id,
    }


@router.delete("/{tweet_id}")
async def delete_tweet(
    tweet_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    result = await session.execute(select(Tweet).where(Tweet.id == tweet_id))
    tweet = result.scalar_one_or_none()

    if tweet is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "result": False,
                "error_type": "NotFound",
                "error_message": "Tweet not found",
            },
        )

    if tweet.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "result": False,
                "error_type": "Forbidden",
                "error_message": "Cannot delete another user's tweet",
            },
        )

    await session.execute(delete(Tweet).where(Tweet.id == tweet_id))
    await session.commit()

    return {"result": True}
