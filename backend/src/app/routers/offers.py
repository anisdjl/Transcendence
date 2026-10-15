"""
Routes for job offers.

References:
- https://fastapi.tiangolo.com/tutorial/bigger-applications/#another-module-with-apirouter
"""

from fastapi import APIRouter, Depends, status
from sqlalchmey.orm import Session

from app import schemas
from app.database import get_db
from app.models import JobOffer

offers_router = APIRouter(
    prefix="/offers", tags=["offers"], responses={404: {"description": "Not found"}}
)


fake_items_db = {"plumbus": {"name": "Plumbus"}, "gun": {"name": "Portal Gun"}}


@offers_router.get("/")
async def read_offers() -> list[JobOffer]:
    return fake_items_db


@offers_router.get("/{offer_id}")
async def read_job_offer() -> JobOffer:
    pass


@offers_router.post(
    "", response_model=schemas.JobOfferResponse, status_code=status.HTTP_201_CREATED
)
async def create_job_offer(
    offer: schemas.JobOfferCreate, db: Session = Depends(get_db)
) -> JobOffer:
    """
    Creates a new job offer that respects the schemas.

    Returns the job offer with its ID.
    """

    db_offer = JobOffer(offer.model_dump())

    db.add(db_offer)
    db.commit()
    # Retrieve the ID created by the db
    db.refresh(db_offer)

    return db_offer
