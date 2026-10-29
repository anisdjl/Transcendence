"""
Common assets for this module.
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

NON_NULLABLE_XP = {"title"}

EMBEDDING_FIELDS = {"bio", "skill_ids"}

# ----------------------------------------- #
# Services
# ----------------------------------------- #

def get_current_student_profile(
        current_user: Annotated[User, Depends(get_current_user)]
) -> StudentProfile:
    """
    Returns the profile of the logged student.
    """

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students have experiences and education"
        )
    return current_user.student_profile


StudentDep: TypeAlias = Annotated[StudentProfile, Depends(get_current_student_profile)]
DbDep: TypeAlias = Annotated[Session, Depends(get_db)]

def _get_owned(db: Session, model: Any, item_id: int, profile: StudentProfile) -> Any:
    """
    Get the row of any model with this id, belonging to a given profile.

    Returns the corresponding or 404.
    """

    item = db.scalar(
        select(model)
        .where(model.id == item_id, model.student_id == profile.id)
    )
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not found"
        )
    return item


def _apply_update(item: Any, update: BaseModel) -> Any:
    data = update.model_dump(exclude_unset=True)

    null_fields = sorted(f for f in NON_NULLABLE_XP if f in data and data[f] is None)
    if null_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot be set to null: {', '.join(null_fields)}"
        )

    try:
        _check_dates(
            data.get("start_date", item.start_date),
            data.get("end_date", item.end_date),
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )

    for key, value in data.items():
        setattr(item, key, value)

__all__ = (
    "EMBEDDING_FIELDS",
    "NON_NULLABLE",
    "NON_NULLABLE_XP",
    "DbDep",
    "StudentDep",
    "_apply_update",
    "_get_owned",
)
