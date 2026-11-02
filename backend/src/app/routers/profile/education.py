"""
Endpoints for education.
"""

from fastapi import APIRouter, Request, Response, status

from app.dependencies import CurrentUserDep, DbDep, StudentDep
from app.models import Education
from app.reco import hooks
from app.schemas.student_education import EducationIn, EducationOut, EducationUpdate
from app.services.profile import _apply_update, _get_owned

router = APIRouter()

# ----------------------------------------- #
# Education endpoints
# ----------------------------------------- #

@router.get("", response_model=list[EducationOut])
def get_education_list(profile: StudentDep) -> list[EducationOut]:
    return profile.education


@router.post("", response_model=EducationOut, status_code=status.HTTP_201_CREATED)
def post_education(
    education_in: EducationIn,
    profile: StudentDep,
    db:DbDep,
    current_user: CurrentUserDep,
    request: Request
) -> EducationOut:
    item = Education(**education_in.model_dump())
    profile.education.append(item)

    # > Update user profile embedding HERE
    hooks.on_user_update(current_user, request)

    db.commit()
    db.refresh(item)
    return item


@router.patch("/{education_id}",
              response_model=EducationOut)
def patch_education(
    education_id: int,
    education_update: EducationUpdate,
    profile: StudentDep,
    db: DbDep,
    current_user: CurrentUserDep,
    request: Request
) -> EducationOut:
    item = _get_owned(db, Education, education_id, profile)
    _apply_update(item, education_update)

    # > Update user profile embedding HERE
    hooks.on_user_update(current_user, request)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{education_id}",
               status_code=status.HTTP_204_NO_CONTENT)
def delete_education(
    education_id: int,
    profile: StudentDep,
    db: DbDep,
    current_user: CurrentUserDep,
    request: Request
) -> Response:
    item = _get_owned(db, Education, education_id, profile)
    profile.education.remove(item)
    hooks.on_user_update(current_user, request)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
