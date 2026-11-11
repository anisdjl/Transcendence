"""
Endpoints related to the user's profile picture.
"""

from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, File, UploadFile, HTTPException, status

from app.dependencies import CurrentUserDep, DbDep

router=APIRouter(prefix="/api", tags=["files"])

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

@router.patch("/profile-picture")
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


