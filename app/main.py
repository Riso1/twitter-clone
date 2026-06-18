from fastapi import FastAPI

from app.database import Base, engine
from app.models import Follow, Like, Media, Tweet, User  # noqa: F401

app = FastAPI(
    title="Twitter Clone API",
    description="Backend for Skillbox Python Advanced diploma project",
    version="0.1.0",
)


@app.on_event("startup")
async def create_tables() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
