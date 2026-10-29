"""
Services for student profile endpoints.
"""

from typing import Any

from app.models import (
    ContractType,
    Skill,
    StudentContractType,
    StudentLocationPreference,
    StudentProfile,
    StudentSkill,
    User,
)
from app.schemas.profile import StudentProfileUpdate
from fastapi import HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

NON_NULLABLE_XP = {"title"}

# ----------------------------------------- #
# Services
# ----------------------------------------- #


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


def _replace_skills(db: Session, profile: StudentProfile, skill_ids: list[int]) -> None:
        skills = _fetch_by_ids(db, Skill, skill_ids, "skill")
        current = {ss.skill_id: ss for ss in profile.skills}
        profile.skills = [current.get(s.id) or StudentSkill(skill=s) for s in skills]


def _replace_contract_types(
    db: Session, profile: StudentProfile, contract_type_ids: list[int]
) -> None:
    contract_types = _fetch_by_ids(db, ContractType, contract_type_ids, "contract type")
    current = {ct.contract_type_id: ct for ct in profile.contract_types}
    profile.contract_types = [
        current.get(ct.id) or StudentContractType(contract_type=ct)
        for ct in contract_types
    ]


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
