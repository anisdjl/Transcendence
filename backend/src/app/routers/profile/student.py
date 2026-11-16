"""
Endpoints for student profile.
"""

from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Request, status

from app.dependencies import CurrentUserDep, DbDep
from app.models import StudentDaily
from app.reco import hooks
from app.schemas.users import UserOut, UserUpdate
from app.services.profile import _check_new_email, apply_student_profile_update
from sqlalchemy.dialects.postgresql import insert

router = APIRouter()


@router.get("", response_model=UserOut)
def get_profile(current_user: CurrentUserDep, db: DbDep):
    if current_user.role == "student" and current_user.student_profile is not None:
        stmt = (insert(StudentDaily).values(
            student_id=current_user.student_profile.id,
            day=datetime.now(UTC).date(),
            campus=current_user.student_profile.campus,
        ).on_conflict_do_nothing(
            index_elements=["student_id", "day"],
        ))
        db.execute(stmt)
        db.commit()
    return current_user


@router.patch("/edit", response_model=UserOut)
def update_profile(
    request: Request,
    user: UserUpdate,
    db: DbDep,
    current_user: CurrentUserDep,
):
    user_update = user.model_dump(exclude_unset=True, exclude={"student_update"})

    if "email" in user_update:
        _check_new_email(db, current_user, user_update["email"])

    if user.student_update is not None and current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Staff accounts do not have a student profile to update",
        )

    for key, value in user_update.items():
        setattr(current_user, key, value)

    refresh_embedding = False
    if user.student_update is not None:
        refresh_embedding = apply_student_profile_update(
            db, current_user.student_profile, user.student_update
        )

    if refresh_embedding:
        hooks.on_user_update(current_user, request)

    db.commit()
    db.refresh(current_user)
    return current_user
