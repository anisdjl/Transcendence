"""
Endpoints for student profile.
"""
from typing import Annotated, Any, TypeAlias

from pydantic import BaseModel
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Education, StudentProfile, User, WorkExperience
from app.routers.users import get_current_user
from app.schemas.student_education import EducationIn, EducationOut, EducationUpdate
from app.schemas import _check_dates

router = APIRouter(prefix="/student-profile", tags=["student-profile"])

NON_NULLABLE = {
    "first_name",
    "last_name",
    "campus",
    "desired_roles",
    "accepted_remote_levels",
    "skill_ids",
    "contract_type_ids",
    "location_preferences",
}

EMBEDDING_FIELDS = {"bio", "skill_ids"}

StudentDep: TypeAlias = Annotated[StudentProfile, Depends(get_current_student_profile)]
DbDep: TypeAlias = Annotated[Session, Depends(get_db)]

# CORE
# GET /{id}
# PATCH /{id}

# HELPERS
# GET /work-experiences
# POST /work-experiences
# PATCH /work-experiences/{id}
# DELETE /work-experiences/{id}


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

    null_fields = sorted(f for f in NON_NULLABLE if f in data and data[f] is None)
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


# ----------------------------------------- #
# Education endpoints
# ----------------------------------------- #

@router.get("/education", response_model=list[EducationOut])
def get_education_list(profile: StudentDep) -> list[EducationOut]:
    return profile.education


@router.post("/education", response_model=EducationOut, status_code=status.HTTP_201_CREATED)
def post_education(education_in: EducationIn, profile: StudentDep, db:DbDep
) -> EducationOut:
    item = Education(**education_in.model_dump())
    profile.education.append(item)

    # > Update user profile embedding HERE

    db.commit()
    db.refresh()
    return item


@router.patch("/education/{id}",
              response_model=EducationOut)
def path_education(
    education_id: int,
    education_update: EducationUpdate,
    profile: StudentDep,
    db: DbDep
) -> EducationOut:
    item = _get_owned(db, Education, education_id, profile)
    _apply_update(item, EducationUpdate)

    # > Update user profile embedding HERE

    db.commit()
    db.refresh(item)
    return item


@router.delete("/education/{id}",
               status_code=status.HTTP_204_NO_CONTENT)
def delete_education(
    education_id: int,
    profile: StudentDep,
    db: DbDep
) -> Response:
    item = _get_owned(db, Education, education_id, profile)
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
