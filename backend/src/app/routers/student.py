"""
Endpoints for student profile.
"""
from typing import Annotated, Any, TypeAlias

from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Education, StudentProfile, User, WorkExperience
from app.routers.users import get_current_user
from app.schemas import _check_dates
from app.schemas.student_education import EducationIn, EducationOut, EducationUpdate
from app.schemas.student_work_experience import (
    WorkExperienceIn,
    WorkExperienceOut,
    WorkExperienceUpdate,
)

router = APIRouter(prefix="/student-profile", tags=["student-profile"])

