"""
Routes for job offers.

- GET /offers/                          -> list of job offers
- GET /offers/saved                     -> list of job offers
- GET /offers/applied                   -> list of job offers
- GET /offers/recommended               -> list of job offers
- GET /offers/{offer_id}/similar-offers -> list of job offers
- POST /offers/                         -> one created offer

References:
- https://fastapi.tiangolo.com/tutorial/bigger-applications/#another-module-with-apirouter
"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models import (
    JobOffer,
    JobSkill,
    Skill,
    StudentOfferInteraction,
    StudentProfile,
    User,
)
from app.reco import hooks
from app.schemas.offers import JobOfferIn, JobOfferOut
from app.services.offers import job_offer_out_options

router = APIRouter(
    prefix="/offers", tags=["offers"], responses={404: {"description": "Not found"}}
)


# -------------------------------------------------------------- #
# User-filtered job offers' list (searching parameters)          #
# -------------------------------------------------------------- #


class SearchParamsIn(BaseModel):
    """
    SearchParams contains all the filters a student choose.

    Add constraints.
    """

    search_bar: str
    company_name: str
    # remote_level_preferences: # 0, 1, 2, or None
    # ...


@router.get("/", response_model=list[JobOfferOut])
def get_offers_by_filter(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    search_params: SearchParamsIn,
) -> list[JobOfferOut]:
    """
    Returns a list of job offers that match the filters required by the user.

    Question: should we add a search_param object ?
    """


# -------------------------------------------------------------- #
# Pre-filtered job offers lists (saved, applied, recommended...) #
# -------------------------------------------------------------- #


# GET - saved offers
@router.get("/saved", response_model=list[JobOfferOut])
def get_saved_offers(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[JobOfferOut]:
    """
    Returns saved offers of the current user.
    """

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Non student users can not get saved offers.",
        )

    stmt = (
        select(JobOffer).options(*job_offer_out_options())
        .join(
            StudentOfferInteraction, JobOffer.id == StudentOfferInteraction.job_offer_id
        )
        .join(StudentProfile, StudentProfile.id == StudentOfferInteraction.student_id)
        .where(
            StudentProfile.user_id == current_user.id,
            JobOffer.is_confirmed.is_(True),
            StudentOfferInteraction.saved_at.is_not(None),
            StudentOfferInteraction.masked_at.is_(None),
        )
        .order_by(StudentOfferInteraction.saved_at.desc())
    )

    print(stmt)

    saved_job_offers = db.scalars(stmt).all()

    return list(saved_job_offers)


# GET - applied offers
@router.get("/applied", response_model=list[JobOfferOut])
def get_applied_offers(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> list[JobOfferOut]:
    """
    Returns applied offers of the current user.
    """

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Non student users can not get applied offers.",
        )

    stmt = (
        select(JobOffer).options(*job_offer_out_options())
        .join(
            StudentOfferInteraction, JobOffer.id == StudentOfferInteraction.job_offer_id
        )
        .join(StudentProfile, StudentProfile.id == StudentOfferInteraction.student_id)
        .where(
            StudentProfile.user_id == current_user.id,
            JobOffer.is_confirmed.is_(True),
            StudentOfferInteraction.applied_at.is_not(None),
            StudentOfferInteraction.masked_at.is_(None),
        )
        .order_by(StudentOfferInteraction.applied_at.desc())
    )

    print(stmt)

    applied_job_offers = db.scalars(stmt).all()

    return list(applied_job_offers)


@router.get("/{offer_id}/similar-offers", response_model=list[JobOfferOut])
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
def get_job_offer_by_id(
    offer_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> JobOfferOut:
    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can get an offer",
        )
    job_offer = db.get(JobOffer, offer_id, options=job_offer_out_options())
    if job_offer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found"
        )
    return job_offer


# -------------------------------------------------------------- #
# Creation of a job offer (any user)                             #
# -------------------------------------------------------------- #


@router.post("/", response_model=JobOfferOut, status_code=status.HTTP_201_CREATED)
def create_job_offer(
    offer: JobOfferIn, db: Annotated[Session, Depends(get_db)], request: Request
) -> JobOfferOut:
    """
    Creates a new job offer that respects the schemas.

    Returns the job offer with its ID.
    """

    db_offer = JobOffer(**offer.model_dump(exclude={"skill_ids", "company", "location"}))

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
    return db.scalars(
        select(JobOffer)
        .where(JobOffer.id == db_offer.id)
        .options(*job_offer_out_options())
    ).one()


# -------------------------------------------------------------- #
# Deletion of a job offer (staff only)                           #
# -------------------------------------------------------------- #
