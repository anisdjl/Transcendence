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
from app.services.game import add_xp, create_award_if_not_present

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

    db_interaction = hooks.on_new_interaction(
        db,
        student,
        job_offer,
        interaction.model_dump(exclude_unset=True, exclude={"job_offer_id"}),
    )
    
    if db_interaction.applied_at is not None:
        add_xp(db, current_user.student_profile.id, 50)
        create_award_if_not_present(db, current_user.student_profile.id, "FIRST_APPLY")
    
    db.commit()
    db.refresh(db_interaction)

    return db_interaction
