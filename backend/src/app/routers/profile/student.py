"""
Endpoints for student profile.
"""
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    User,
)
from app.reco import hooks
from app.routers.users import _check_new_email, get_current_user
from app.schemas.users import UserOut, UserUpdate

router = APIRouter()


NON_NULLABLE = {
    "first_name",
    "last_name",
    "campus",
}

EMBEDDING_FIELDS = {"bio", "skill_ids"}


def _reject_nulls(data: dict[str, Any]) -> None:
    null_fields = sorted(f for f in NON_NULLABLE if f in data and data[f] is None)
    if null_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot be set to null: {', '.join(null_fields)}",
        )


def _fetch_by_ids(db: Session, model: Any, ids: list[int], label: str) -> list:
    """
    Returns the rows of model matching ids.

    422 if one of them does not exist.
    """
    unique_ids = list(dict.fromkeys(ids))
    rows = db.scalars(select(model).where(model.id.in_(unique_ids))).all()
    if len(rows) != len(unique_ids):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unknown {label} id",
        )
    return rows



oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


@router.get("", response_model=UserOut)
def get_profile(current_user: Annotated[User, Depends(get_current_user)]):
    return current_user


@router.patch("/edit", response_model=UserOut)
def update_profile(
    request: Request,
    user: UserUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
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
