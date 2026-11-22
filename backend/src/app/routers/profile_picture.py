"""
Endpoints related to the user's profile picture.
"""

from fastapi import APIRouter, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select

from app.dependencies import CurrentUserDep, DbDep
from app.models import User
from app.services.profile_picture import (
    EXT_TO_MIME,
    PATH_PROFILE_PICTURE,
    read_upload_limited,
    remove_profile_picture_file,
    save_profile_picture,
)

router = APIRouter(prefix="/api/profile-picture", tags=["picture"])


@router.put("", status_code=status.HTTP_204_NO_CONTENT)
def upload_profile_picture(file: UploadFile, user: CurrentUserDep, db: DbDep) -> None:
    """
    Uploads a new profile picture (replaces the previous one).
    """
    raw = read_upload_limited(file)
    save_profile_picture(user, raw, db)


# Ajouter la pp a tous les endpoints qui renvoie un profil utilisateur ou student ?

# endpoint pour recuperer par id ? Endpoint different ou non ?


def _picture_response(filename: str | None) -> FileResponse:
    not_found = HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, detail="no profile picture"
    )
    if filename is None:
        raise not_found
    dest = PATH_PROFILE_PICTURE / filename
    if not dest.is_file():
        raise not_found
    return FileResponse(
        path=dest,
        media_type=EXT_TO_MIME[dest.suffix.lower()],
        content_disposition_type="inline",
    )


@router.get("")
def get_profile_picture(
    user: CurrentUserDep,
) -> FileResponse:
    return _picture_response(user.profile_picture)


@router.get("/{user_id}")
def get_user_profile_picture(
    user_id: int, _: CurrentUserDep, db: DbDep
) -> FileResponse:
    return _picture_response(
        db.scalar(select(User.profile_picture).where(User.id == user_id))
    )


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile_picture(user: CurrentUserDep, db: DbDep) -> None:
    if user.profile_picture is None:
        return

    old_filename = user.profile_picture
    user.profile_picture = None
    db.commit()
    remove_profile_picture_file(old_filename)
