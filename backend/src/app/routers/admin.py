import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, status
from jwt.exceptions import PyJWTError
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import JobOffer, User
from ..settings import settings

router = APIRouter(prefix="/api/admin", tags=["admin"])


class AdminStatsOverviw(BaseModel):
    total_users: int
    pending_job_offers: int


class JobOfferSummary(BaseModel):
    id: int
    title: str
    company: str
    created_at: str


class AdminDashboardResponse(BaseModel):
    stats: AdminStatsOverviw
    pending_offers: list[JobOfferSummary]


def get_current_admin_staff_user(
    access_token: str | None = Cookie(default=None), db: Session = Depends(get_db)
):
    credentials_execption = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-authentificate": "Bearer"},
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

    if not user or user.role != "staff" and user.role != "admin":
        raise credentials_execption

    return user


@router.post("/dashboard", response_model=AdminDashboardResponse)
def update_admin(
    user: User = Depends(get_current_admin_staff_user), db: Session = Depends(get_db)
):
    total_users = db.scalar(select(func.count(User.id)))
    pending_offers_count = db.scalar(
        select(func.count(JobOffer.id)).where(JobOffer.is_confirmed == False)
    )
    pending_offers = db.scalars(
        select(JobOffer)
        .where(JobOffer.is_confirmed == False)
        .order_by(JobOffer.created_at.desc())
        .limit(10) # je ne suis pas sur de la limite
    ).all()
    total_offers_count = db.scalars(
		select(JobOffer)
		.order_by(JobOffer.created_at.desc())
		.limit(10) # je ne suis pas sur de la limite
	)
    return {
        "stats": {
            "total_users": total_users,
            "pending_job_offers": pending_offers_count,
        },
        "pending_offers": pending_offers,
    }
