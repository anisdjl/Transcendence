from .admin import router, get_current_admin_staff_user
from ..schemas.offers import JobOfferRestoreIn

from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import APIRouter, Cookie, Depends, HTTPException, Query, Response, status
from jwt.exceptions import PyJWTError
from pydantic import BaseModel
from sqlalchemy import func, select

from app.dependencies import DbDep
from app.models.job import ContractType
from app.models.student import StudentProfile
from app.schemas.student_contract_type import OfferPerContractOut

from ..models import Company, JobOffer, StudentDaily, StudentOfferInteraction, User
from ..schemas.company import CompanyOut
from ..settings import settings

def get_offer_for_update(db: DbDep, offer_id: int) -> JobOffer:
    offer = db.execute(select(JobOffer).where(JobOffer.id == offer_id).with_for_update()).scalar_one_or_none()
    if offer is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Offer not found")
    return offer

def get_pending_offer(db: DbDep, offer_id: int) -> JobOffer:
    offer = get_offer_for_update(db, offer_id)
    if offer.is_confirmed or not offer.active:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Offer already reviewed or closed",
        )
    return offer


def get_archived_offer(db: DbDep, offer_id: int) -> JobOffer:
    offer = get_offer_for_update(db, offer_id)
    if offer.active:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Offer is not archived",
        )
    return offer


@router.post("/offers/{offer_id}/accept")
def accept_offer(offer_id: int, user: Annotated[User, Depends(get_current_admin_staff_user)],db: DbDep):
    offer = get_pending_offer(db, offer_id)
    offer.is_confirmed = True
    db.commit()


@router.post("/offers/{offer_id}/reject")
def reject_offer(offer_id: int,user: Annotated[User, Depends(get_current_admin_staff_user)],db: DbDep):
    offer = get_pending_offer(db, offer_id)
    offer.active = False
    offer.closed_at = datetime.now(UTC)
    db.commit()


@router.post("/offers/{offer_id}/restore")
def restore_offer(offer_id: int,payload: JobOfferRestoreIn,user: Annotated[User, Depends(get_current_admin_staff_user)],db: DbDep) -> Response:
    offer = get_archived_offer(db, offer_id)
    offer.expires_at = payload.expires_at
    offer.closed_at = None
    offer.active = True
    db.commit()


@router.delete("/offers/{offer_id}/delete")
def delete_archived_offer(offer_id: int,user: Annotated[User, Depends(get_current_admin_staff_user)],db: DbDep,) -> Response:
    offer = get_archived_offer(db, offer_id)
    db.delete(offer)
    db.commit()
