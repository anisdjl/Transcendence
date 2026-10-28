from fastapi import APIRouter, Depends, HTTPException, status, Response, Cookie, File, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
import json
from app.settings import settings
from uuid import uuid4

from ..database import get_db
from .users import get_current_user
from ..models import StudentProfile, User
from pathlib import Path

router=APIRouter(prefix="/api", tags=["files"])

pathcv = Path("/app/downloads/cv")

@router.post("/post-cv")
def UploadCV(file: UploadFile, user: User = Depends (get_current_user), db: Session = Depends(get_db)):
    if user.student_profile is None:
        raise HTTPException(403, "a student profile is necessary")
    if file.content_type != "application/pdf" :  # AND file.content_type != "application/png" AND file.content_type != "application/jpeg"
            raise HTTPException(415, "the CV must be a PDF format")
    file.filename = f"{uuid4()}.pdf"
    dest = pathcv / file.filename
    try:
        DeleteCV()
        with open(dest, "wb") as cout:
            cout.write(file.file.read())
        user.student_profile.cv_file = file.filename
        db.commit()
    except Exception:
         dest.unlink(missing_ok=True)
         raise

@router.get("/get-cv")
def GetCV(user: User = Depends (get_current_user), db: Session = Depends(get_db)):
    if user.student_profile is None or user.student_profile.cv_file is None:
        return
    dest= pathcv / user.student_profile.cv_file
    if not dest.is_file():
        raise HTTPException(404, "file not found")
    return(FileResponse(path=dest, media_type="application/pdf",
            filename="cv.pdf",))


@router.delete("/delete-cv")
def DeleteCV(user: User = Depends (get_current_user), db: Session = Depends(get_db)):
    if user.student_profile is None or user.student_profile.cv_file is None:
        return
    dest= pathcv / user.student_profile.cv_file
    dest.unlink(missing_ok=True)
    user.student_profile.cv_file = None
    db.commit()
    return {"message": "file deleted"}

@router.get("/get-personal-info-json")
def GetPersonalInfo(user: User = Depends (get_current_user), db: Session = Depends(get_db)):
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