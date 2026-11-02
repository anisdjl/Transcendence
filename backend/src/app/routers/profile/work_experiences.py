"""
Endpoints for work experiences.
"""


from fastapi import APIRouter, Request, Response, status

from app.dependencies import CurrentUserDep, DbDep, StudentDep
from app.models import WorkExperience
from app.reco import hooks
from app.schemas.student_work_experience import (
    WorkExperienceIn,
    WorkExperienceOut,
    WorkExperienceUpdate,
)
from app.services.profile import _apply_update, _get_owned

router = APIRouter()

# ----------------------------------------- #
# Work Experiences endpoints
# ----------------------------------------- #

@router.get("", response_model=list[WorkExperienceOut])
def get_work_experiences_list(profile: StudentDep) -> list[WorkExperienceOut]:
    return profile.work_experiences


@router.post("", response_model=WorkExperienceOut, status_code=status.HTTP_201_CREATED)
def post_work_experience(
    work_experience_in: WorkExperienceIn,
    profile: StudentDep,
    db:DbDep,
    current_user: CurrentUserDep,
    request: Request
) -> WorkExperienceOut:
    item = WorkExperience(**work_experience_in.model_dump())
    profile.work_experiences.append(item)

    # > Update user profile embedding HERE
    hooks.on_user_update(current_user, request)

    db.commit()
    db.refresh(item)
    return item


@router.patch("/{experience_id}",
              response_model=WorkExperienceOut)
def patch_work_experience(
    experience_id: int,
    work_experience_update: WorkExperienceUpdate,
    profile: StudentDep,
    db: DbDep,
    current_user: CurrentUserDep,
    request: Request
) -> WorkExperienceOut:
    item = _get_owned(db, WorkExperience, experience_id, profile)
    _apply_update(item, work_experience_update)

    # > Update user profile embedding HERE
    hooks.on_user_update(current_user, request)

    db.commit()
    db.refresh(item)
    return item


@router.delete("/{experience_id}",
               status_code=status.HTTP_204_NO_CONTENT)
def delete_work_experience(
    experience_id: int,
    profile: StudentDep,
    db: DbDep,
    current_user: CurrentUserDep,
    request: Request
) -> Response:
    item = _get_owned(db, WorkExperience, experience_id, profile)
    profile.work_experiences.remove(item)
    hooks.on_user_update(current_user, request)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
