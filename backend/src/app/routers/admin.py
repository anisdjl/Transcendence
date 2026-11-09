from app.models.job import ContractType
from app.schemas.student_contract_type import OfferPerContractOut

import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, status
from jwt.exceptions import PyJWTError
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from datetime import date, datetime, timedelta, timezone

from app.models import ContractType

from ..database import get_db
from ..models import JobOffer, User
from ..settings import settings

router = APIRouter(prefix="/api/admin", tags=["admin"])


class AdminStatsOverviw(BaseModel):
    total_users: int
    pending_job_offers: int
    total_offers_count: int


class AdminDashboardResponse(BaseModel):
    stats: AdminStatsOverviw
    offer_per_contract_type: list[OfferPerContractOut]


def get_current_admin_staff_user(
    access_token: str | None = Cookie(default=None), db: Session = Depends(get_db)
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
    user: User = Depends(get_current_admin_staff_user), db: Session = Depends(get_db)
):
    total_users = db.scalar(select(func.count(User.id)))
    pending_offers_count = db.scalar(
        select(func.count(JobOffer.id)).where(JobOffer.is_confirmed == False)
    )
    total_offers_count = db.scalar(select(func.count(JobOffer.id)))
    recent_offers_count = db.scalar(select(func.count(JobOffer.id)).where(JobOffer.is_confirmed == True, JobOffer.active == True, JobOffer.created_at >= datetime.now(timezone.utc) - timedelta(days=7))
    )
    return {
        "stats": {
            "total_users": total_users,
            "pending_job_offers": pending_offers_count,
            "total_offers_count": total_offers_count,
            "recent_offers_count": recent_offers_count
        },
        "offer_per_contract_type" : get_offer_per_contract_type(db)
    }

def get_offer_per_contract_type(db: Session):
    stmt = (select(
            ContractType.id.label("contract_type_id"),
            ContractType.name.label("contract_type"),
            func.count(JobOffer.id).label("total"))
        .select_from(JobOffer)
        .where(
            JobOffer.is_confirmed.is_(True),
            JobOffer.active.is_(True))
        .join(ContractType)
        .group_by(ContractType.id, ContractType.name)
    )
    return [dict(row) for row in db.execute(stmt).mappings()]

def get_pending_offer(db: Session, offer_id: int) -> JobOffer:
    offer = db.execute(select(JobOffer).where(JobOffer.id == offer_id).with_for_update()).scalar_one_or_none() #with pour eviter la concurrence
    if offer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Offer not found",)
    if offer.is_confirmed or not offer.active:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail="Offer already reviewed or closed",)
    return offer

@router.post("/offers/{offer_id}/accept")
def accept_offer(offer_id: int, user: User = Depends(get_current_admin_staff_user),db: Session = Depends(get_db)):
    offer = get_pending_offer(db, offer_id)
    offer.is_confirmed = True
    db.commit()


@router.post("/offers/{offer_id}/reject")
def reject_offer(offer_id: int, user: User = Depends(get_current_admin_staff_user), db: Session = Depends(get_db)):
    offer = get_pending_offer(db, offer_id)
    offer.active = False
    offer.closed_at = datetime.now(timezone.utc) #on garde en archive pour l'instant les offres, on supprime si pas d'utilisation
    db.commit()
