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

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session
from ..ratelimiting import limiter
from app.dependencies import CurrentUserDep, get_current_user, get_db
from app.models import (
    Company,
    ContractType,
    Experience,
    JobOffer,
    JobRole,
    JobSkill,
    Location,
    Skill,
    StudentOfferInteraction,
    StudentProfile,
    User,
)
from app.reco import hooks
from app.schemas.offers import JobOfferIn, JobOfferOut
from app.services.offers import job_offer_out_options
from app.services.profile import fetch_by_ids
from .filters import PageResponse

router = APIRouter(
    prefix="/api/offers", tags=["offers"], responses={404: {"description": "Not found"}}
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
@limiter.limit("10/minute")
def get_saved_offers(
    request: Request,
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
        select(JobOffer)
        .options(*job_offer_out_options())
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

    saved_job_offers = db.scalars(stmt).all()

    return list(saved_job_offers)


# GET - applied offers
@router.get("/applied", response_model=list[JobOfferOut])
@limiter.limit("10/minute")
def get_applied_offers(
    request: Request,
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
        select(JobOffer)
        .options(*job_offer_out_options())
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

    applied_job_offers = db.scalars(stmt).all()

    return list(applied_job_offers)


# GET - recommended offers
@router.get("/recommended", response_model=PageResponse[JobOfferOut])
@limiter.limit("10/minute")
def get_recommended_offers(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
):
    """
    Returns recommended offers of the current user.
    """

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Non student users can not get recommended offers.",
        )

    items, total_items, total_pages = hooks.on_get_recommended_jobOffers(db, current_user.student_profile, page=page, page_size=page_size)

    return {
        "items": items,
        "page": page,
        "page_size": page_size,
        "total_itepms": total_items,
        "total_pages": total_pages,
    }

@router.get("/{offer_id}/similar-offers", response_model=list[JobOfferOut])
@limiter.limit("10/minute")
def get_similar_offers(
    request: Request,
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
@limiter.limit("10/minute")
def get_job_offer_by_id(
    request: Request,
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

# Relationship name on JobOffer, model, label for the error message.
_OFFER_REFERENCES = (
    ("company", Company, "company"),
    ("location", Location, "location"),
    ("job_role", JobRole, "job role"),
    ("contract_type", ContractType, "contract type"),
    ("experience", Experience, "experience"),
)
_REFERENCE_FIELDS = {field for field, _, _ in _OFFER_REFERENCES}


def _load_offer_references(db: Session, offer: JobOfferIn) -> dict:
    """
    Returns {relationship_name: row} for each reference in the offer.

    422 if a referenced row does not exist.
    """

    rows = {}
    for field, model, label in _OFFER_REFERENCES:
        ref = getattr(offer, field)
        if ref is None:
            continue
        row = db.get(model, ref.id)
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Unknown {label} id",
            )
        rows[field] = row
    return rows


@router.post("/", response_model=JobOfferOut, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def create_job_offer(
    request: Request,
    offer: JobOfferIn,
    db: Annotated[Session, Depends(get_db)],
    current_user: CurrentUserDep,
    request: Request,
) -> JobOffer:
    """
    Creates a job offer submitted by the current user (student or staff).

    The offer is not confirmed: a staff member must review it.
    """

    db_offer = JobOffer(
        **offer.model_dump(exclude=_REFERENCE_FIELDS | {"skills", "application_url"}),
        **_load_offer_references(db, offer),
        application_url=str(offer.application_url),
        submitted_by_user_id=current_user.id,
        is_confirmed=False,
        active=True,
        published_at=datetime.now(UTC),
    )

    # skill id -> is_necessary (a duplicated skill keeps its last value)
    necessary_by_skill_id = {s.skill.id: s.is_necessary for s in offer.skills}
    if necessary_by_skill_id:
        skills = fetch_by_ids(db, Skill, list(necessary_by_skill_id), "skill")
        db_offer.skills = [
            JobSkill(skill=skill, is_necessary=necessary_by_skill_id[skill.id])
            for skill in skills
        ]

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
