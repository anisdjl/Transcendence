from pathlib import Path
from typing import Annotated
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Response,
    UploadFile,
    status,
)
from fastapi.responses import FileResponse

from app.dependencies import DbDep, get_current_user

from ..models import User
from ..services.profile_picture import remove_profile_picture_file

router = APIRouter(prefix="/api", tags=["files"])

pathcv = Path("/app/downloads/cv")
max_size = 5000000
extension: dict = {
    "application/pdf": ".pdf",
    "image/png": ".png",
    "image/jpeg": ".jpeg",
}
r_extension: dict[str, str] = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpeg": "image/jpeg",
}


@router.post("/post-cv")
def UploadCV(
    file: UploadFile,
    user: Annotated[User, Depends(get_current_user)],
    db: DbDep,
):
    if user.student_profile is None:
        raise HTTPException(403, "a student profile is necessary")
    elif file.content_type not in ("application/pdf", "image/png", "image/jpeg"):
        raise HTTPException(415, "the CV must be a PDF, jpeg or png format")
    elif file.size is not None and file.size > max_size:
        raise HTTPException(413, f"The file must not exceed {max_size / 1000000}MB")
    file.filename = f"{uuid4()}{extension[file.content_type]}"
    dest = pathcv / file.filename
    old_cv = None
    if user.student_profile.cv_file:
        old_cv = pathcv / user.student_profile.cv_file
    try:
        with open(dest, "wb") as cout:
            cout.write(file.file.read())
        user.student_profile.cv_file = file.filename
        db.commit()
    except Exception:
        db.rollback()
        dest.unlink(missing_ok=True)
        raise
    if old_cv is not None:
        old_cv.unlink(missing_ok=True)


@router.get("/get-cv")
def GetCV(user: Annotated[User, Depends(get_current_user)], db: DbDep):
    if user.student_profile is None or user.student_profile.cv_file is None:
        return
    dest = pathcv / user.student_profile.cv_file
    if not dest.is_file():
        raise HTTPException(404, "file not found")
    cv_extension = dest.suffix.lower()
    return FileResponse(
        path=dest,
        media_type=f"{r_extension[cv_extension]}",
        filename=f"cv{cv_extension}",
    )


@router.delete("/delete-cv")
def DeleteCV(user: Annotated[User, Depends(get_current_user)], db: DbDep):
    if user.student_profile is None or user.student_profile.cv_file is None:
        return
    dest = pathcv / user.student_profile.cv_file
    dest.unlink(missing_ok=True)
    user.student_profile.cv_file = None
    db.commit()
    return {"message": "file deleted"}


@router.get("/get-personal-info-json")
def GetPersonalInfo(user: Annotated[User, Depends(get_current_user)], db: DbDep):
    dest: dict[str, dict[str, object]] = {}
    dest["user"] = {
        "id": user.id,
        "login": user.login,
        "email": user.email,
        "role": user.role,
        "is_a2f_enabled": user.is_a2f_enabled,
        "created_at": user.created_at,
        "updated_at": user.updated_at,
        "student_profile": None,
    }
    if user.student_profile is not None:
        dest["student_profile"] = {
            "first_name": user.student_profile.first_name,
            "last_name": user.student_profile.last_name,
            "phone": user.student_profile.phone,
            "bio": user.student_profile.bio,
        }
    return dest


@router.delete("/delete-account")
def DeleteAccount(user: Annotated[User, Depends(get_current_user)], db: DbDep):
    cv_path = None
    if user.student_profile is not None and user.student_profile.cv_file:
        cv_path = pathcv / Path(user.student_profile.cv_file).name
    try:
        db.delete(user)
        db.flush()
        if cv_path is not None:
            cv_path.unlink(missing_ok=True)
        db.commit()
    except Exception:
        db.rollback()
        raise

    profile_picture = user.profile_picture
    remove_profile_picture_file(profile_picture)

    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("temp_auth_token", path="/")
    return response
