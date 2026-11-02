"""
Routes definitions for events.

Events are not stored: each one updates the interaction between the current
student and an offer, and through it the student's profile.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models import JobOffer, StudentOfferInteraction, User
from app.models.interaction import StudentOfferInteractions
from app.reco import hooks
from app.schemas.interaction import (
    StudentOfferInteractionOut,
    StudentOfferInteractionUpdate,
)

router = APIRouter(
    prefix="/interaction", tags=["interaction"], responses={404: {"description": "Not found"}}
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
    """

    student = current_user.student_profile
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can interact with offers",
        )

    db_interaction = db.get(
        StudentOfferInteraction,
        {"student_id": student.id, "job_offer_id": interaction.job_offer_id})
    if db_interaction is None:
        # creer une une interaction
        new_interaction = StudentOfferInteraction(**interaction.model_dump())
        student.nb_interactions += 1
    else:
        # update une interaction


    db.commit()
    db.refresh(interaction)

    return interaction
