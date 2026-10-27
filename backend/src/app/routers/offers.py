"""
Routes for job offers.

References:
- https://fastapi.tiangolo.com/tutorial/bigger-applications/#another-module-with-apirouter
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import schemas
from app.database import get_db
from app.models import JobOffer, JobSkill, Skill, User
from app.reco import hooks
from app.routers.users import get_current_user

router = APIRouter(
    prefix="/offers", tags=["offers"], responses={404: {"description": "Not found"}}
)


# Search - hard filters
@router.get(
        "/",
        response_model=list[schemas.JobOfferResponse]
        )
def get_offers_by_filter() -> list[schemas.JobOfferResponse]:
    pass

# GET - saved offers
@router.get(
        "/saved",
        response_model=list[schemas.JobOfferResponse]
        )
def get_saved_offers(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
) -> list[schemas.JobOfferResponse]:
    """
    Returns saved offers of the current user.
    """
    pass


# GET - applied offers
@router.get(
        "/applied",
        response_model=list[schemas.JobOfferResponse]
        )
def get_applied_offers(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
) -> list[schemas.JobOfferResponse]:
    """
    Returns applied offers of the current user.
    """
    pass


@router.get(
    "/{offer_id}/similar-offers",
    response_model=list[schemas.JobOfferResponse],
)
def get_similar_offers(
    offer_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[JobOffer]:
    """
    Returns offers similar to `offer_id`, excluding the ones the current
    student already saved or applied for.
    """

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can get similar offers",
        )

    job_offer = db.get(JobOffer, offer_id)
    if job_offer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found"
        )

    return hooks.on_get_similar_jobOffers(
        db, job_offer, current_user.student_profile.id, k=5
    )


@router.get("/{offer_id}")
def read_job_offer(
    offer_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> schemas.JobOfferResponse:
    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can get an offer",
        )
    job_offer = db.get(JobOffer, offer_id)
    if job_offer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found"
        )
    return job_offer


@router.post(
    "/", response_model=schemas.JobOfferResponse, status_code=status.HTTP_201_CREATED
)
def create_job_offer(
    offer: schemas.JobOfferCreate,
    db: Annotated[Session, Depends(get_db)],
    request: Request,
) -> schemas.JobOfferResponse:
    """
    Creates a new job offer that respects the schemas.

    Returns the job offer with its ID.
    """

    db_offer = JobOffer(**offer.model_dump(exclude={"skill_ids"}))

    if offer.skill_ids:
        skills = db.scalars(select(Skill).where(Skill.id.in_(offer.skill_ids))).all()
        if len(skills) != len(set(offer.skill_ids)):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Unknown skill id",
            )
        db_offer.skills = [JobSkill(skill=skill) for skill in skills]

    hooks.on_jobOffer_create(db_offer, request)

    db.add(db_offer)
    db.commit()
    db.refresh(db_offer)

    return db_offer
