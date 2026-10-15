"""
Routes for job offers.

References:
- https://fastapi.tiangolo.com/tutorial/bigger-applications/#another-module-with-apirouter
"""

from fastapi import APIRouter, HTTPException, status

# from app.models import JobOffer
from app.schemas import JobOffer

offers_router = APIRouter(
    prefix="/offers",
    tags=["offers"],
    responses={404: {"description": "Not found"}}
)


fake_items_db = {"plumbus": {"name": "Plumbus"}, "gun": {"name": "Portal Gun"}}


@offers_router.get("/")
async def read_offers() -> list[JobOffer]:
    return fake_items_db


@offers_router.get("/{offer_id}")
async def read_job_offer() -> JobOffer:
    pass


@offers_router.post("", status_code=status.HTTP_201_CREATED)
async def create_job_offer(offer: JobOffer) -> None:
    # inserer offer dans la db
    return None
