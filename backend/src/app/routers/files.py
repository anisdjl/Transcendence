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

CV_DIRECTORY = Path("/app/downloads/cv")

@router.post("/post_files")
def UploadCV(file: UploadFile, user: User = Depends (get_current_user), db: Session = Depends(get_db)):
    if user.student_profile is None:
        raise HTTPException(403, "a student profile is necessary")
    if file.content_type != "application/pdf":
            raise HTTPException(415, "the CV must be a PDF format")
    file.filename = f"{uuid4()}.pdf"
    dest = CV_DIRECTORY / file.filename
    try:
        with open(dest, "wb") as cout:
            cout.write(file.file.read())
        user.student_profile.cv_file = file.filename
        db.commit()
    except Exception:
         dest.unlink(missing_ok=True)
         raise
    return {"message": "cv registred", "filename" : file.filename}

@router.get("/get_files")
def GetCV(user: User = Depends (get_current_user), db: Session = Depends(get_db)):
    if user.student_profile is None or user.student_profile.cv_file is None:
        return
    dest= CV_DIRECTORY / user.student_profile.cv_file
    if not dest.is_file():
        raise HTTPException(404, "file not found")
    return(FileResponse(path=dest, media_type="application/pdf",
            filename="cv.pdf",))

