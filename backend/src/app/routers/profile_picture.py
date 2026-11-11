"""
Endpoints related to the user's profile picture.
"""

from fastapi import APIRouter, HTTPException, UploadFile, status
from fastapi.responses import FileResponse

from app.dependencies import CurrentUserDep, DbDep
from app.services.profile_picture import (
    EXT_TO_MIME,
    PATH_PROFILE_PICTURE,
    read_upload_limited,
    remove_profile_picture_file,
    save_profile_picture,
)

router = APIRouter(prefix="/api/profile-picture", tags=["files"])


@router.put("", status_code=status.HTTP_204_NO_CONTENT)
def upload_profile_picture(
    file: UploadFile,
    user: CurrentUserDep,
    db: DbDep
) -> None:
    """
    Uploads a new profile picture (replaces the previous one).
    """
    raw = read_upload_limited(file)
    save_profile_picture(user, raw, db)


# Ajouter la pp a tous les endpoints qui renvoie un profil utilisateur ou student ?

# endpoint pour recuperer par id ? Endpoint different ou non ?


@router.get("")
def get_profile_picture(
    user: CurrentUserDep,
) -> FileResponse:
    not_found = HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="the user does not have a profile picture",
    )
    if user.profile_picture is None:
        raise not_found

    dest = PATH_PROFILE_PICTURE / user.profile_picture
    if not dest.is_file():
        raise not_found
    picture_extension = dest.suffix.lower()
    return FileResponse(
        path=dest,
        media_type=EXT_TO_MIME[picture_extension],
        filename=f"profile_picture{picture_extension}")


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile_picture(
    user: CurrentUserDep,
    db: DbDep
) -> None:
    if user.profile_picture is None:
        return

    old_filename = user.profile_picture
    user.profile_picture = None
    db.commit()
    remove_profile_picture_file(old_filename)
