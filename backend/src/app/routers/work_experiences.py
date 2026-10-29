"""
Endpoints for work experiences.
"""


from fastapi import APIRouter, Response, status

from app.models import WorkExperience
from app.routers import DbDep, StudentDep
from app.routers.users import _apply_update, _get_owned
from app.schemas.student_work_experience import (
    WorkExperienceIn,
    WorkExperienceOut,
    WorkExperienceUpdate,
)

router = APIRouter(prefix="/student-profile", tags=["student-profile"])

# ----------------------------------------- #
# Work Experiences endpoints
# ----------------------------------------- #

@router.get("/work-experiences", response_model=list[WorkExperienceOut])
def get_work_experiences_list(profile: StudentDep) -> list[WorkExperienceOut]:
    return profile.work_experiences


@router.post("/work-experiences", response_model=WorkExperienceOut, status_code=status.HTTP_201_CREATED)
def post_work_experience(work_experience_in: WorkExperienceIn, profile: StudentDep, db:DbDep
) -> WorkExperienceOut:
    item = WorkExperience(**work_experience_in.model_dump())
    profile.work_experiences.append(item)

    # > Update user profile embedding HERE

    db.commit()
    db.refresh()
    return item


@router.patch("/work-experiences/{id}",
              response_model=WorkExperienceOut)
def patch_work_experience(
    work_experience_id: int,
    work_experience_update: WorkExperienceUpdate,
    profile: StudentDep,
    db: DbDep
) -> WorkExperienceOut:
    item = _get_owned(db, WorkExperience, work_experience_id, profile)
    _apply_update(item, work_experience_update)

    # > Update user profile embedding HERE

    db.commit()
    db.refresh(item)
    return item


@router.delete("/work-experiences/{id}",
               status_code=status.HTTP_204_NO_CONTENT)
def delete_work_experience(
    work_experience_id: int,
    profile: StudentDep,
    db: DbDep
) -> Response:
    item = _get_owned(db, WorkExperience, work_experience_id, profile)
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
