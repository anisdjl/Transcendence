"""
Endpoints for education.
"""

from fastapi import APIRouter, Response, status

from app.models import Education
from app.routers import DbDep, StudentDep, _apply_update, _get_owned
from app.schemas.student_education import EducationIn, EducationOut, EducationUpdate

router = APIRouter(prefix="/student-profile", tags=["student-profile"])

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
def patch_education(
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
