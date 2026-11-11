"""
Endpoints related to the user's profile picture.
"""

from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, File, UploadFile, HTTPException, status, Response
from fastapi.responses import FileResponse

from app.dependencies import CurrentUserDep, DbDep

router=APIRouter(prefix="/api/profile-picture", tags=["files"])

PATH_PROFILE_PICTURE = Path("/app/downloads/profile-picture")
MAX_SIZE = 5000000
extension: dict = {
     "image/png" : ".png",
     "image/jpeg" : ".jpeg"
}

r_extension: dict[str, str] = {
    ".png": "image/png",
    ".jpeg": "image/jpeg",
}

@router.patch("")
def upload_profile_picture(
    file: UploadFile,
    user: CurrentUserDep,
    db: DbDep
) -> None:
    """
    Uploads a new profile picture.

    Question: should we make POST and PATCH or just PATCH ?
    """

    if file.content_type not in (extension):
        raise HTTPException(
            status_code=415,
            detail="unsupported media type"
        )
    elif file.size is not None and file.size > MAX_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"the file must not exceed {MAX_SIZE / 1000000}MB"
        )

    file.filename = f"{uuid4()}{extension[file.content_type]}"
    dest = PATH_PROFILE_PICTURE / file.filename
    old_profile_picture = None
    if user.profile_picture:
        old_profile_picture = PATH_PROFILE_PICTURE / user.profile_picture

    try:
        with open(dest, "wb") as cout:
            cout.write(file.file.read())
        user.profile_picture = file.filename
        db.commit()
    except Exception:
        db.rollback()
        dest.unlink(missing_ok=True)
        raise
    if old_profile_picture is not None:
        old_profile_picture.unlink(missing_ok=True)


# Ajouter la pp a tous les endpoints qui renvoie un profil utilisateur ou student ?

# endpoint pour recuperer par id ? Endpoint different ou non ?


@router.get("")
def get_cv(
    user: CurrentUserDep,
) -> FileResponse | Response:
    if user.profile_picture is None:
        return Response(
            status_code=status.HTTP_204_NO_CONTENT,
            detail="the user does not have a profile picture")

    dest = PATH_PROFILE_PICTURE / user.profile_picture
    if not dest.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,  # Is this the right code?
            detail="not found"
        )
    picture_extension = dest.suffix.lower()
    return FileResponse(
        path=dest,
        media_type=f"{r_extension[picture_extension]}",
        filename=f"profile_picture_{user.first_name + picture_extension}")


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile_picture(
    user: CurrentUserDep,
    db: DbDep
) -> Response:
    if user.profile_picture is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="no profile picture found"
        )

    dest = PATH_PROFILE_PICTURE / user.profile_picture
    dest.unlink(missing_ok=True)
    user.profile_picture = None
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT, detail="no content")

