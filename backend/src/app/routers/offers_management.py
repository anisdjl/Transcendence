from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select

from app.dependencies import DbDep
from app.models import JobOffer, User
from app.schemas.offers import JobOfferRestoreIn

from .admin import get_current_admin_staff_user

router = APIRouter(prefix="/api/admin/offers", tags=["admin"])


def get_offer_for_update(db: DbDep, offer_id: int) -> JobOffer:
    offer = db.execute(
        select(JobOffer).where(JobOffer.id == offer_id).with_for_update()
    ).scalar_one_or_none()
    if offer is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Offer not found"
        )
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


@router.post("/{offer_id}/accept")
def accept_offer(
    offer_id: int,
    user: Annotated[User, Depends(get_current_admin_staff_user)],
    db: DbDep,
):
    offer = get_pending_offer(db, offer_id)
    offer.is_confirmed = True
    db.commit()


@router.post("/{offer_id}/reject")
def reject_offer(
    offer_id: int,
    user: Annotated[User, Depends(get_current_admin_staff_user)],
    db: DbDep,
):
    offer = get_pending_offer(db, offer_id)
    offer.active = False
    offer.closed_at = datetime.now(UTC)
    db.commit()


@router.post("/{offer_id}/restore")
def restore_offer(
    offer_id: int,
    payload: JobOfferRestoreIn,
    user: Annotated[User, Depends(get_current_admin_staff_user)],
    db: DbDep,
) -> Response:
    offer = get_archived_offer(db, offer_id)
    offer.expires_at = payload.expires_at
    offer.closed_at = None
    offer.active = True
    db.commit()


@router.delete("/{offer_id}/delete")
def delete_archived_offer(
    offer_id: int,
    user: Annotated[User, Depends(get_current_admin_staff_user)],
    db: DbDep,
) -> Response:
    offer = get_archived_offer(db, offer_id)
    db.delete(offer)
    db.commit()


@router.post("/{offer_id}/archive")
def archive_offer(
    offer_id: int,
    user: Annotated[User, Depends(get_current_admin_staff_user)],
    db: DbDep,
):
    offer = get_offer_for_update(db, offer_id)
    if offer.active is False:
        raise HTTPException( status_code=status.HTTP_409_CONFLICT,detail="Offer is already archived")
    offer.active = False
    offer.closed_at = datetime.now(UTC)
    db.commit()