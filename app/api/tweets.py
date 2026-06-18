from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.dependencies import get_current_user
from app.models import Follow, Like, Media, Tweet, User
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

    if tweet_data.tweet_media_ids:
        medias_result = await session.execute(
            select(Media).where(
                Media.id.in_(tweet_data.tweet_media_ids),
                Media.uploaded_by_id == current_user.id,
                Media.tweet_id.is_(None),
            )
        )
        medias = medias_result.scalars().all()

        for media in medias:
            media.tweet_id = tweet.id

        await session.commit()

    return {
        "result": True,
        "tweet_id": tweet.id,
    }


@router.get("")
async def get_tweets_feed(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    following_subquery = (
        select(Follow.following_id)
        .where(Follow.follower_id == current_user.id)
        .subquery()
    )

    tweets_result = await session.execute(
        select(Tweet, User, func.count(Like.id).label("likes_count"))
        .join(User, User.id == Tweet.author_id)
        .outerjoin(Like, Like.tweet_id == Tweet.id)
        .where(Tweet.author_id.in_(select(following_subquery)))
        .group_by(Tweet.id, User.id)
        .order_by(func.count(Like.id).desc(), Tweet.created_at.desc())
    )
    tweets_rows = tweets_result.all()

    tweets = []

    for tweet, author, _likes_count in tweets_rows:
        media_result = await session.execute(
            select(Media).where(Media.tweet_id == tweet.id)
        )
        medias = media_result.scalars().all()

        likes_result = await session.execute(
            select(User)
            .join(Like, Like.user_id == User.id)
            .where(Like.tweet_id == tweet.id)
        )
        liked_users = likes_result.scalars().all()

        tweets.append(
            {
                "id": tweet.id,
                "content": tweet.content,
                "attachments": [media.file_path for media in medias],
                "author": {
                    "id": author.id,
                    "name": author.name,
                },
                "likes": [
                    {
                        "user_id": liked_user.id,
                        "name": liked_user.name,
                    }
                    for liked_user in liked_users
                ],
            }
        )

    return {
        "result": True,
        "tweets": tweets,
    }


@router.post("/{tweet_id}/likes")
async def like_tweet(
    tweet_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    tweet_result = await session.execute(select(Tweet).where(Tweet.id == tweet_id))
    tweet = tweet_result.scalar_one_or_none()

    if tweet is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "result": False,
                "error_type": "NotFound",
                "error_message": "Tweet not found",
            },
        )

    like_result = await session.execute(
        select(Like).where(
            Like.user_id == current_user.id,
            Like.tweet_id == tweet_id,
        )
    )
    existing_like = like_result.scalar_one_or_none()

    if existing_like is None:
        session.add(Like(user_id=current_user.id, tweet_id=tweet_id))
        await session.commit()

    return {"result": True}


@router.delete("/{tweet_id}/likes")
async def unlike_tweet(
    tweet_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> dict:
    await session.execute(
        delete(Like).where(
            Like.user_id == current_user.id,
            Like.tweet_id == tweet_id,
        )
    )
    await session.commit()

    return {"result": True}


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
