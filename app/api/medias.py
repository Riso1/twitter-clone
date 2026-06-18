from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.dependencies import get_current_user
from app.models import Media, User

router = APIRouter(prefix="/api/medias", tags=["medias"])

MEDIA_DIR = Path("media")


@router.post("")
async def upload_media(
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    file: UploadFile = File(...),
) -> dict:
    MEDIA_DIR.mkdir(exist_ok=True)

    extension = Path(file.filename or "").suffix
    filename = f"{uuid4().hex}{extension}"
    file_path = MEDIA_DIR / filename

    content = await file.read()
    file_path.write_bytes(content)

    media = Media(
        filename=file.filename or filename,
        file_path=f"/media/{filename}",
        uploaded_by_id=current_user.id,
    )

    session.add(media)
    await session.commit()
    await session.refresh(media)

    return {
        "result": True,
        "media_id": media.id,
    }
