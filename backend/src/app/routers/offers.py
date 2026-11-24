"""
Routes for job offers.

- GET /offers/                          -> list of job offers
- GET /offers/saved                     -> list of job offers
- GET /offers/applied                   -> list of job offers
- GET /offers/recommended               -> list of job offers
- GET /offers/{offer_id}/similar-offers -> list of job offers
- POST /offers/                         -> one created offer
- PATCH /offers/{offer_id}              -> confirmed offer (or 204 if rejected)
- DELETE /offers/{offer_id}             -> 204

References:
- https://fastapi.tiangolo.com/tutorial/bigger-applications/#another-module-with-apirouter
"""

import math
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.logo.logo import GetLogoUrl
from app.dependencies import CurrentUserDep, DbDep, get_current_user, get_db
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
from app.routers.filters import JobOffersFilters, PageResponse
from app.schemas.offers import (
    CompanyIn,
    JobOfferIn,
    JobOfferOut,
    JobOfferOutStudent,
    JobOfferOutStudentDetails,
    RefIn,
)
from app.services.offers import job_offer_out_options
from app.services.profile import fetch_by_ids

from ..ratelimiting import limiter

router = APIRouter(
    prefix="/api/offers", tags=["offers"], responses={404: {"description": "Not found"}}
)


# -------------------------------------------------------------- #
# User-filtered job offers' list (searching parameters)          #
# -------------------------------------------------------------- #

# GET - offers


@router.get("", response_model=PageResponse[JobOfferOutStudent])
def get_offers(
    filters: Annotated[JobOffersFilters, Depends()],
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    contract_type_ids: Annotated[list[int] | None, Query()] = None,
    location_ids: Annotated[list[int] | None, Query()] = None,
    skill_ids: Annotated[list[int] | None, Query()] = None,
    experience_ids: Annotated[list[int] | None, Query()] = None,
):
    student = current_user.student_profile
    stmt = (select(JobOffer).join(Company).where(JobOffer.is_confirmed.is_(True), JobOffer.active.is_(True)))

    if student is not None:
        masked_offer_ids = select(StudentOfferInteraction.job_offer_id).where(
            StudentOfferInteraction.student_id == student.id,
            StudentOfferInteraction.masked_at.is_not(None),
        )
        stmt = stmt.where(JobOffer.id.not_in(masked_offer_ids))

    if filters.q and filters.q.strip():
        term = f"%{filters.q.strip()}%"
        stmt = stmt.where(
            JobOffer.title.ilike(term)
            | JobOffer.description.ilike(term)
            | Company.name.ilike(term)
            | JobOffer.skills.any(JobSkill.skill.has(Skill.name.ilike(term)))
        )

    if filters.title:
        stmt = stmt.where(JobOffer.title.ilike(f"%{filters.title}%"))

    if filters.company:
        stmt = stmt.where(Company.name.ilike(f"%{filters.company}%"))

    if contract_type_ids:
        stmt = stmt.where(JobOffer.contract_type_id.in_(contract_type_ids))

    if location_ids:
        stmt = stmt.where(JobOffer.location_id.in_(location_ids))

    if skill_ids:
        stmt = stmt.where(JobOffer.skills.any(JobSkill.skill_id.in_(skill_ids)))

    if experience_ids:
        stmt = stmt.where(JobOffer.experience_id.in_(experience_ids))

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_items = db.scalar(count_stmt) or 0

    if filters.sort_by == "company":
        sort_column = Company.name
    else:
        sort_column = getattr(JobOffer, filters.sort_by)

    if filters.order == "desc":
        stmt = stmt.order_by(sort_column.desc())
    else:
        stmt = stmt.order_by(sort_column.asc())

    stmt = stmt.order_by(JobOffer.id.asc())
    offset = (filters.page - 1) * filters.page_size
    stmt = stmt.offset(offset).limit(filters.page_size)

    offers = db.scalars(stmt.options(*job_offer_out_options())).all()

    saved_ids = set()

    if student is not None and offers:
        saved_ids = set(
            db.scalars(
                select(StudentOfferInteraction.job_offer_id).where(
                    StudentOfferInteraction.student_id == student.id,
                    StudentOfferInteraction.job_offer_id.in_(
                        [offer.id for offer in offers]
                    ),
                    StudentOfferInteraction.saved_at.is_not(None),
                )
            ).all()
        )

    items = []

    for offer in offers:
        data = JobOfferOut.model_validate(offer).model_dump()
        items.append(JobOfferOutStudent(**data, is_saved=offer.id in saved_ids))

    total_pages = math.ceil(total_items / filters.page_size) if total_items > 0 else 1

    return {
        "items": items,
        "total": total_items,
        "page": filters.page,
        "page_size": filters.page_size,
        "total_pages": total_pages,
    }


# -------------------------------------------------------------- #
# Pre-filtered job offers lists (saved, applied, recommended...) #
# -------------------------------------------------------------- #


# GET - saved offers
@router.get("/saved", response_model=PageResponse[JobOfferOut])
# @limiter.limit("10/minute")
def get_saved_offers(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=1, ge=1, le=50),
):
    """
    Returns saved offers of the current user.
    """

    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Non student users can not get saved offers.",
        )

    base_query = (
        select(JobOffer.id)
        .join(
            StudentOfferInteraction, JobOffer.id == StudentOfferInteraction.job_offer_id
        )
        .where(
            StudentOfferInteraction.student_id == current_user.student_profile.id,
            JobOffer.is_confirmed.is_(True),
            StudentOfferInteraction.saved_at.is_not(None),
            StudentOfferInteraction.masked_at.is_(None),
        )
    )

    total_items = db.scalar(select(func.count()).select_from(base_query.subquery()))
    total_pages = math.ceil(total_items / page_size) if total_items > 0 else 0

    offset = (page - 1) * page_size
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
        .offset(offset)
        .limit(page_size)
    )

    saved_job_offers = db.scalars(stmt).all()

    return {
        "items": saved_job_offers,
        "page": page,
        "page_size": page_size,
        "total": total_items,
        "total_pages": total_pages,
    }


# GET - applied offers


@router.get("/applied", response_model=PageResponse[JobOfferOutStudentDetails])
# @limiter.limit("10/minute")
def get_applied_offers(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=50),
):
    """
    Returns paginated applied offers of the current user.
    """
    if current_user.student_profile is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Non student users can not get applied offers.",
        )

    student_id = current_user.student_profile.id

    base_query = (
        select(JobOffer.id)
        .join(
            StudentOfferInteraction, JobOffer.id == StudentOfferInteraction.job_offer_id
        )
        .where(
            StudentOfferInteraction.student_id == student_id,
            JobOffer.is_confirmed.is_(True),
            StudentOfferInteraction.applied_at.is_not(None),
            StudentOfferInteraction.masked_at.is_(None),
        )
    )

    total_items = (
        db.scalar(select(func.count()).select_from(base_query.subquery())) or 0
    )
    total_pages = math.ceil(total_items / page_size) if total_items > 0 else 0

    offset = (page - 1) * page_size
    stmt = (
        select(JobOffer, StudentOfferInteraction)
        .options(*job_offer_out_options())
        .join(
            StudentOfferInteraction, JobOffer.id == StudentOfferInteraction.job_offer_id
        )
        .where(
            StudentOfferInteraction.student_id == current_user.student_profile.id,
            StudentOfferInteraction.applied_at.is_not(None),
            StudentOfferInteraction.masked_at.is_(None),
            JobOffer.is_confirmed.is_(True),
        )
        .order_by(StudentOfferInteraction.applied_at.desc())
        .offset(offset)
        .limit(page_size)
    )

    rows = db.execute(stmt).all()

    items = []

    for offer, interaction in rows:
        data = JobOfferOut.model_validate(offer).model_dump()
        items.append(
            JobOfferOutStudentDetails(
                **data,
                is_saved=interaction.saved_at is not None,
                applied_at=interaction.applied_at,
                masked_at=interaction.masked_at,
            )
        )

    return {
        "items": items,
        "page": page,
        "page_size": page_size,
        "total": total_items,
        "total_pages": total_pages,
    }


# GET - recommended offers
@router.get("/recommended", response_model=PageResponse[JobOfferOut])
# @limiter.limit("10/minute")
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

    items, total_items, total_pages = hooks.on_get_recommended_jobOffers(
        db, current_user.student_profile, page=page, page_size=page_size
    )

    return {
        "items": items,
        "page": page,
        "page_size": page_size,
        "total": total_items,
        "total_pages": total_pages,
    }


@router.get(
    "/{offer_id}/similar-offers", response_model=PageResponse[JobOfferOutStudent]
)
# @limiter.limit("10/minute")
def get_similar_offers(
    request: Request,
    offer_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=1, ge=1, le=50),
):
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

    offers, total, total_pages = hooks.on_get_similar_jobOffers(
        db,
        job_offer,
        current_user.student_profile.id,
        page=page,
        page_size=page_size,
    )

    items = []

    for offer in offers:
        data = JobOfferOut.model_validate(offer).model_dump()
        items.append(JobOfferOutStudent(**data, is_saved=False))

    return {
        "items": items,
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": total_pages,
    }


@router.get("/{offer_id}")
# @limiter.limit("10/minute")
def get_job_offer_by_id(
    request: Request,
    offer_id: int,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> JobOfferOutStudentDetails:
    if current_user.student_profile is None and current_user.role not in ("staff", "admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only students can get an offer",
        )
    job_offer = db.get(JobOffer, offer_id, options=job_offer_out_options())

    # An unconfirmed offer is only visible to staff and to its submitter.
    # 404 rather than 403, so its existence is not revealed.
    can_read_unconfirmed = (
        current_user.role in ("staff", "admin")
        or (job_offer is not None and job_offer.submitted_by_user_id == current_user.id)
    )
    if job_offer is None or (not job_offer.is_confirmed and not can_read_unconfirmed):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found"
        )

    is_saved = False
    applied_at = None
    masked_at = None

    if current_user.student_profile is not None:
        interaction = db.scalar(
            select(StudentOfferInteraction).where(
                StudentOfferInteraction.student_id == current_user.student_profile.id,
                StudentOfferInteraction.job_offer_id == offer_id,
            )
        )

        if interaction is not None:
            is_saved = interaction.saved_at is not None
            applied_at = interaction.applied_at
            masked_at = interaction.masked_at

    data = JobOfferOut.model_validate(job_offer).model_dump()

    return JobOfferOutStudentDetails(
        **data,
        is_saved=is_saved,
        applied_at=applied_at,
        masked_at=masked_at,
    )


# -------------------------------------------------------------- #
# Creation of a job offer (any user)                             #
# -------------------------------------------------------------- #

# Relationship name on JobOffer, model, label for the error message.
# `company` is handled apart by _resolve_company (it can be a new company).
_OFFER_REFERENCES = (
    ("location", Location, "location"),
    ("job_role", JobRole, "job role"),
    ("contract_type", ContractType, "contract type"),
    ("experience", Experience, "experience"),
)
_REFERENCE_FIELDS = {field for field, _, _ in _OFFER_REFERENCES} | {"company"}


def _resolve_company(db: Session, company: RefIn | CompanyIn) -> Company:
    """
    Returns the company of the offer.

    - RefIn: the existing company, 422 if it does not exist.
    - CompanyIn: an existing company with the same siren (or the same name,
      case-insensitive), otherwise a new company. The new company is not
      added to the session: it is saved with the offer, in the same commit.
    """

    if isinstance(company, RefIn):
        row = db.get(Company, company.id)
        if row is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Unknown company id",
            )
        return row

    if company.siren is not None:
        existing = db.scalar(select(Company).where(Company.siren == company.siren))
    else:
        existing = db.scalar(
            select(Company)
            .where(func.lower(Company.name) == company.name.lower())
            .order_by(Company.id)
            .limit(1)
        )
    if existing is not None:
        return existing

    website = str(company.url_website) if company.url_website else None
    return Company(
        name=company.name,
        siren=company.siren,
        url_website=website,
        url_logo=GetLogoUrl(company.name, website),
    )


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
        company=_resolve_company(db, offer.company),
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
# Staff-only helpers                                             #
# -------------------------------------------------------------- #


def _get_offer_as_staff(offer_id: int, db: Session, user: User) -> JobOffer:
    """Checks that the user is staff, then returns the offer or raises 404."""

    if user.role not in ("staff", "admin"):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed")

    offer = db.get(JobOffer, offer_id)
    if offer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found"
        )
    return offer


def _delete_offer(offer: JobOffer, db: Session, request: Request) -> Response:
    db.delete(offer)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# -------------------------------------------------------------- #
# Patch a job offer (staff only)                                 #
# -------------------------------------------------------------- #


@router.patch(
    "/{offer_id}",
    response_model=JobOfferOut,
    responses={204: {"description": "Offer rejected and deleted"}},
)
def validate_offer(
    offer_id: int,
    is_confirmed: Annotated[bool, Query()],
    request: Request,
    db: DbDep,
    user: CurrentUserDep,
):
    """
    Validates (is_confirmed=true) or rejects (is_confirmed=false) a pending offer.

    A rejected offer is deleted. Only a staff member can do it.
    """

    offer = _get_offer_as_staff(offer_id, db, user)

    if offer.is_confirmed:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Offer already confirmed"
        )

    if not is_confirmed:
        return _delete_offer(offer, db, request)

    offer.is_confirmed = True
    db.commit()

    return db.scalars(
        select(JobOffer)
        .where(JobOffer.id == offer_id)
        .options(*job_offer_out_options())
    ).one()


# -------------------------------------------------------------- #
# Deletion of a job offer (staff only)                           #
# -------------------------------------------------------------- #


@router.delete("/{offer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_offer(
    offer_id: int,
    request: Request,
    db: DbDep,
    user: CurrentUserDep,
) -> Response:
    """
    Deletes an offer (confirmed or not).

    Only staff members can delete an offer.
    """

    offer = _get_offer_as_staff(offer_id, db, user)
    return _delete_offer(offer, db, request)
