from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from app.api.medias import router as medias_router
from app.api.users import router as users_router
from app.api.tweets import router as tweets_router
from app.database import Base, engine
from app.models import Follow, Like, Media, Tweet, User  # noqa: F401
from app.exceptions import http_exception_handler

app = FastAPI(
    title="Twitter Clone API",
    description="Backend for Skillbox Python Advanced diploma project",
    version="0.1.0",
)

app.add_exception_handler(HTTPException, http_exception_handler)
app.include_router(users_router)
app.include_router(tweets_router)


@app.on_event("startup")
async def create_tables() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(medias_router)
app.mount("/media", StaticFiles(directory="media"), name="media")
