"""
Endpoints for student profile.
"""
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import (
    ContractType,
    Skill,
    StudentContractType,
    StudentLocationPreference,
    StudentProfile,
    StudentSkill,
    User,
)
from app.reco import hooks
from app.routers.users import get_current_user
from app.schemas.student import StudentProfileUpdate
from app.schemas.users import UserOut, UserUpdate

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


def _replace_skills(db: Session, profile: StudentProfile, skill_ids: list[int]) -> None:
    skills = _fetch_by_ids(db, Skill, skill_ids, "skill")
    
    current = {}
    for s in skills:
        current[s.skill_id] = s
    
    profile.skills = []
    for s in skills:
        known_skill = current.get(s.id)
        if known_skill:
            skill_to_add = known_skill
        else:
            skill_to_add = StudentSkill(skill=s)
        profile.skills.append(skill_to_add)


def _replace_contract_types(
    db: Session, profile: StudentProfile, contract_type_ids: list[int]
) -> None:
    contract_types = _fetch_by_ids(db, ContractType, contract_type_ids, "contract type")
    
    current = {}
    for ct in contract_types:
        current[ct.contract_type_id] = ct

    profile.contract_types = []
    for ct in contract_types:
        known_type = current.get(ct.id)
        if known_type:
            contract_to_add = known_type
        else:
            contract_to_add = StudentContractType(contract_type=ct)
        profile.contract_types.append(contract_to_add)


def apply_student_profile_update(
    db: Session, profile: StudentProfile, update: StudentProfileUpdate
) -> bool:
    """
    Applies update on profile.

    - Refuses null on NON_NULLABLE fields
    - Replaces the relations sent (skills, contract types, locations)
    - setattr for the simple fields

    Returns True if a field used by the embedding was sent.
    """
    data = update.model_dump(exclude_unset=True)
    _reject_nulls(data)

    if "skill_ids" in data:
        _replace_skills(db, profile, data.pop("skill_ids"))
    if "contract_type_ids" in data:
        _replace_contract_types(db, profile, data.pop("contract_type_ids"))

    # Handle locations ?
    if "location_preferences" in data:
        profile.location_preferences = [
            StudentLocationPreference(**loc)
            for loc in data.pop("location_preferences")
        ]

    if "accepted_remote_levels" in data:
        data["accepted_remote_levels"] = sorted(
            {int(level) for level in data["accepted_remote_levels"]}
        )

    for key, value in data.items():
        setattr(profile, key, value)

    return not EMBEDDING_FIELDS.isdisjoint(update.model_fields_set)


def _check_new_email(db: Session, current_user: User, email: str | None) -> None:
    if email is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email cannot be set to null",
        )
    if email == current_user.email:
        return
    if db.scalar(select(User.id).where(User.email == email)) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email already used"
        )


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
