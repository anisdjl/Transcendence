"""
Routes definitions for interactions.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models import JobOffer, StudentOfferInteraction, User
from app.reco import hooks
from app.schemas.interaction import (
    StudentOfferInteractionOut,
    StudentOfferInteractionUpdate,
)
from app.services.game import (
    BADGE_FIRST_APPLY,
    BADGE_FIRST_SAVE,
    XP_APPLY,
    XP_SAVE_OFFER,
    add_xp,
    create_award_if_not_present,
)

router = APIRouter(
    prefix="/api/interaction",
    tags=["interaction"],
    responses={404: {"description": "Not found"}},
)


@router.patch("/", response_model=StudentOfferInteractionOut)
def patch_interaction(
    interaction: StudentOfferInteractionUpdate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> StudentOfferInteraction:
    """
    Creates an interaction if there is none for this offer/user pair,
    updates it otherwise.

    Absent fields are left unchanged. Sending None for a state that already has a date is a conflict, or clears saved_at and masked_at.
    """

    student = current_user.student_profile
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can interact with offers",
        )

    job_offer = db.get(JobOffer, interaction.job_offer_id)
    if job_offer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")

    existing_interaction = db.get(
        StudentOfferInteraction,
        {"student_id": student.id, "job_offer_id": job_offer.id},
    )
    was_applied = (
        existing_interaction.applied_at is not None if existing_interaction else False
    )
    was_saved = (
        existing_interaction.saved_at is not None if existing_interaction else False
    )

    db_interaction = hooks.on_new_interaction(
        db,
        student,
        job_offer,
        interaction.model_dump(exclude_unset=True, exclude={"job_offer_id"}),
    )

    if db_interaction.applied_at is not None and not was_applied:
        add_xp(db, student.id, XP_APPLY)
        create_award_if_not_present(db, student.id, BADGE_FIRST_APPLY)

    if db_interaction.saved_at is not None and not was_saved:
        add_xp(db, student.id, XP_SAVE_OFFER)
        create_award_if_not_present(db, student.id, BADGE_FIRST_SAVE)

    db.commit()
    db.refresh(db_interaction)

    return db_interaction
