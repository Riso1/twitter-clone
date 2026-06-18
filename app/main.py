from pathlib import Path

from fastapi.responses import FileResponse
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from app.api.medias import router as medias_router
from app.api.users import router as users_router
from app.api.tweets import router as tweets_router
from app.database import Base, async_session, engine
from app.models import Follow, Like, Media, Tweet, User  # noqa: F401
from app.exceptions import http_exception_handler

from sqlalchemy import func, select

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

    async with async_session() as session:
        users_count = await session.scalar(select(func.count(User.id)))

        if users_count == 0:
            session.add_all(
                [
                    User(name="Александр", api_key="test"),
                    User(name="Иван", api_key="ivan"),
                ]
            )
            await session.commit()


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(medias_router)

app.mount("/media", StaticFiles(directory="media"), name="media")
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/css", StaticFiles(directory="static/css"), name="css")
app.mount("/js", StaticFiles(directory="static/js"), name="js")


@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> FileResponse:
    return FileResponse(Path("static") / "favicon.ico")


@app.get("/", include_in_schema=False)
async def serve_frontend() -> FileResponse:
    return FileResponse(Path("static") / "index.html")
