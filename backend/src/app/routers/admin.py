from typing import Annotated
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Query, status
from jwt.exceptions import PyJWTError
from pydantic import BaseModel
from sqlalchemy import func, select

from app.dependencies import DbDep

from ..models import JobOffer, User
from app.models import ContractType
from app.models.job import ContractType
from app.models.student import StudentProfile
from app.schemas.student_contract_type import OfferPerContractOut

from ..database import get_db
from ..models import Company, JobOffer, StudentDaily, StudentOfferInteraction, User
from ..schemas.company import CompanyOut
from ..settings import settings

router = APIRouter(prefix="/api/admin", tags=["admin"])


class AdminStatsOverviw(BaseModel):
    total_users: int
    pending_job_offers: int
    total_offers_count: int
    recent_offers_count: int


class RankedOfferOut(BaseModel):
    id: int
    title: str
    company_name: str
    url_logo: str | None
    contract_type: str | None
    count: int


class DailyVisitOut(BaseModel):
    day: datetime
    total: int
    per_campus: dict[str, int]


class RankedCompanyOut(CompanyOut):
    offer_count: int


class AnalyticsRankingsOut(BaseModel):
    viewed_offers: list[RankedOfferOut]
    saved_offers: list[RankedOfferOut]
    companies: list[RankedCompanyOut]


class AdminDashboardResponse(BaseModel):
    stats: AdminStatsOverviw
    offer_per_contract_type: list[OfferPerContractOut]
    rankings: AnalyticsRankingsOut
    daily_visit: list[DailyVisitOut]
    all_campuses: list[str]


def get_current_admin_staff_user(
    db: DbDep,
    access_token: str | None = Cookie(default=None),
):
    credentials_execption = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-authenticate": "Bearer"},
    )

    if not access_token:
        raise credentials_execption

    try:
        payload = jwt.decode(
            access_token, settings.secret_key, algorithms=[settings.algorithm]
        )
        user_id: str | None = payload.get("sub")
        scope: str | None = payload.get("scope")

        if user_id is None or scope == "2fa_pending":
            raise credentials_execption

    except PyJWTError:
        raise credentials_execption

    user = db.get(User, int(user_id))

    if not user or user.role not in ("staff", "admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This access is restrained to staff members",
        )

    return user


@router.get("/dashboard/analytics", response_model=AdminDashboardResponse)
def update_admin(
    db: DbDep,
    user: Annotated[User, Depends(get_current_admin_staff_user)],
    campuses: Annotated[list[str] | None, Query(default=None)],
    contract_types: Annotated[list[str] | None, Query(default=None)],
    periods: int = 0,
):
    total_users = db.scalar(select(func.count(User.id)))
    pending_offers_count = db.scalar(
        select(func.count(JobOffer.id)).where(JobOffer.is_confirmed == False)
    )
    total_offers_count = db.scalar(select(func.count(JobOffer.id)))
    recent_offers_count = db.scalar(
        select(func.count(JobOffer.id)).where(
            JobOffer.is_confirmed == True,
            JobOffer.active == True,
            JobOffer.created_at >= datetime.now(UTC) - timedelta(days=7),
        )
    )
    return {
        "stats": {
            "total_users": total_users,
            "pending_job_offers": pending_offers_count,
            "total_offers_count": total_offers_count,
            "recent_offers_count": recent_offers_count,
        },
        "offer_per_contract_type": get_offer_per_contract_type(
            db, periods, contract_types
        ),
        "rankings": {
            "viewed_offers": get_top_viewed_offers(
                db, periods, campuses, contract_types
            ),
            "saved_offers": get_top_saved_offers(db, periods, campuses),
            "companies": get_top_companies(db, periods),
        },
        "daily_visit": get_daily_visit(db, periods, campuses),
        "all_campuses": get_all_campuses(db),
    }


def get_all_campuses(db: DbDep) -> list[str]:

    return db.scalars(
        select(StudentDaily.campus).distinct().order_by(StudentDaily.campus)
    ).all()


def get_daily_visit(db: DbDep, periods: int, campuses: list[str] | None = None):

    by_campus = (
        select(StudentDaily.day, StudentDaily.campus, func.count().label("visits"))
        .group_by(StudentDaily.day, StudentDaily.campus)
        .subquery()
    )

    stmt = (
        select(
            by_campus.c.day,
            func.sum(by_campus.c.visits).label("total"),
            func.json_object_agg(by_campus.c.campus, by_campus.c.visits).label(
                "per_campus"
            ),
        )
        .group_by(by_campus.c.day)
        .order_by(by_campus.c.day)
    )
    if periods > 0:
        stmt = stmt.where(
            by_campus.c.day >= datetime.now(UTC) - timedelta(days=periods)
        )
    if campuses:
        stmt = stmt.where(by_campus.c.campus.in_(campuses))

    return [dict(row) for row in db.execute(stmt).mappings()]


def get_offer_per_contract_type(
    db: DbDep, periods: int, contract_types: list[str] | None = None
):
    stmt = (
        select(
            JobOffer.contract_type_id,
            ContractType.name.label("contract_type"),
            func.count(JobOffer.id).label("total"),
        )
        .select_from(JobOffer)
        .where(JobOffer.is_confirmed.is_(True), JobOffer.active.is_(True))
        .join(ContractType)
        .group_by(JobOffer.contract_type_id, ContractType.name)
    )
    if periods > 0:
        stmt = stmt.where(
            JobOffer.created_at >= datetime.now(UTC) - timedelta(days=periods)
        )
    if contract_types:
        stmt = stmt.where(ContractType.name.in_(contract_types))
    return [dict(row) for row in db.execute(stmt).mappings()]


def get_top_viewed_offers(
    db: DbDep,
    periods: int,
    campuses: list[str] | None = None,
    contract_types: list[str] | None = None,
):
    viewers = func.count().label("viewers")
    stmt = (
        select(
            JobOffer.id,
            JobOffer.title,
            Company.name.label("company_name"),
            Company.url_logo,
            ContractType.name.label("contract_type"),
            viewers.label("count"),
        )
        .select_from(JobOffer)
        .join(Company)
        .outerjoin(ContractType)
        .join(
            StudentOfferInteraction, StudentOfferInteraction.job_offer_id == JobOffer.id
        )
        .where(
            JobOffer.is_confirmed.is_(True),
            JobOffer.active.is_(True),
            StudentOfferInteraction.clicked_at.is_not(None),
        )
        .group_by(
            JobOffer.id,
            JobOffer.title,
            Company.name,
            Company.url_logo,
            ContractType.name,
        )
        .order_by(viewers.desc(), JobOffer.id)
    )
    if periods > 0:
        stmt = stmt.where(
            StudentOfferInteraction.clicked_at
            >= datetime.now(UTC) - timedelta(days=periods)
        )
    if campuses:
        stmt = stmt.join(
            StudentProfile,
            StudentProfile.id == StudentOfferInteraction.student_id,
        ).where(StudentProfile.campus.in_(campuses))
        if contract_types:
            stmt = stmt.where(ContractType.name.in_(contract_types))
    return [dict(row) for row in db.execute(stmt).mappings()]


def get_top_saved_offers(db: DbDep, periods: int, campuses: list[str] | None = None):
    saves = func.count().label("saves")
    stmt = (
        select(
            JobOffer.id,
            JobOffer.title,
            Company.name.label("company_name"),
            Company.url_logo,
            ContractType.name.label("contract_type"),
            saves.label("count"),
        )
        .select_from(JobOffer)
        .join(Company)
        .outerjoin(ContractType)
        .join(
            StudentOfferInteraction, StudentOfferInteraction.job_offer_id == JobOffer.id
        )
        .where(
            JobOffer.is_confirmed.is_(True),
            JobOffer.active.is_(True),
            StudentOfferInteraction.saved_at.is_not(None),
        )
        .group_by(
            JobOffer.id,
            JobOffer.title,
            Company.name,
            Company.url_logo,
            ContractType.name,
        )
        .order_by(saves.desc(), JobOffer.id)
    )
    if periods > 0:
        stmt = stmt.where(
            StudentOfferInteraction.saved_at
            >= datetime.now(UTC) - timedelta(days=periods)
        )
    if campuses:
        stmt = stmt.join(
            StudentProfile,
            StudentProfile.id == StudentOfferInteraction.student_id,
        ).where(StudentProfile.campus.in_(campuses))
    return [dict(row) for row in db.execute(stmt).mappings()]


def get_top_companies(db: DbDep, periods: int):
    offer_count = func.count(JobOffer.id).label("offer_count")
    stmt = (
        select(
            Company.id, Company.name, Company.url_website, Company.url_logo, offer_count
        )
        .select_from(JobOffer)
        .join(Company)
        .where(JobOffer.is_confirmed.is_(True), JobOffer.active.is_(True))
        .group_by(Company.id, Company.name, Company.url_website, Company.url_logo)
        .order_by(offer_count.desc(), Company.id)
    )
    if periods > 0:
        stmt = stmt.where(
            JobOffer.created_at >= datetime.now(UTC) - timedelta(days=periods)
        )
    return [dict(row) for row in db.execute(stmt).mappings()]


def get_pending_offer(db: DbDep, offer_id: int) -> JobOffer:
    offer = db.execute(
        select(JobOffer).where(JobOffer.id == offer_id).with_for_update()
    ).scalar_one_or_none()  # with pour eviter la concurrence
    if offer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Offer not found",
        )
    if offer.is_confirmed or not offer.active:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Offer already reviewed or closed",
        )
    return offer


@router.post("/offers/{offer_id}/accept")
def accept_offer(
    offer_id: int,
    user: Annotated[User, Depends(get_current_admin_staff_user)],
    db: DbDep,
):
    offer = get_pending_offer(db, offer_id)
    offer.is_confirmed = True
    db.commit()


@router.post("/offers/{offer_id}/reject")
def reject_offer(
    offer_id: int,
    user: Annotated[User, Depends(get_current_admin_staff_user)],
    db: DbDep,
):
    offer = get_pending_offer(db, offer_id)
    offer.active = False
    offer.closed_at = datetime.now(
        UTC
    )  # on garde en archive pour l'instant les offres, on supprime si pas d'utilisation
    db.commit()
