from pydantic import BaseModel, Field


class TweetCreate(BaseModel):
    tweet_data: str = Field(min_length=1, max_length=280)
    tweet_media_ids: list[int] = Field(default_factory=list)
