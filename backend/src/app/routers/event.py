"""
Routes definitions for events.

Events are not stored: each one updates the interaction between the current
student and an offer, and through it the student's profile.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from sqlalchemy.orm import Session

from app.database import get_db
from app.models import JobOffer, StudentOfferInteraction, User
from app.reco import hooks
from app.routers.users import get_current_user
from app.schemas.event import EventIn, InteractionOut

router = APIRouter(
    prefix="/events", tags=["events"], responses={404: {"description": "Not found"}}
)


@router.post("/", response_model=InteractionOut)
def post_event(
    event: EventIn,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> StudentOfferInteraction:
    """
    Applies an event of the current student on an offer.

    Returns the new state of the (student, offer) interaction.
    """

    student = current_user.student_profile
    if student is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can post offers related events",
        )

    job_offer = db.get(JobOffer, event.job_offer_id)
    if job_offer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found"
        )

    interaction = hooks.on_new_event(
        db, student, job_offer, event.event_type, event.dwell_time_seconds
    )

    db.commit()
    db.refresh(interaction)

    return interaction
