import math
from typing import Annotated, Generic, Literal, TypeVar

from fastapi import (
    APIRouter,
    Depends,
    Query,
)
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from typing import Annotated
from ..database import get_db
from ..models import Company, ContractType, Experience, JobOffer, JobSkill, Location, Skill, User
from ..schemas.offers import JobOfferOut, JobOfferOutStaff
from ..services.offers import job_offer_out_options
from .admin import get_current_admin_staff_user
from .auth import get_current_user
from ..schemas.offers import JobOfferOut

router = APIRouter(prefix="/api", tags=["offers"])

T = TypeVar(
    "T"
)  # allow us to receive genereic data, it's the equivalent of the templates in c++


class PageResponse(
    BaseModel, Generic[T]
):  # we do this in case we want to make pagination for users etc
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int


class JobOffersFilters:
    def __init__(
        self,
        # filtres
        q: str | None = Query(default=None, description="search by key word"),
        title: str | None = Query(default=None, description="search in the titles "),
        company: str | None = Query(default=None, description="name of the company"),
        # sorted by
        sort_by: Literal["created_at", "title", "company"] = Query(
            default="created_at"
        ),
        order: Literal["asc", "desc"] = Query(default="desc"),
        # pagination
        page: int = Query(default=1, ge=1, description="number of the page"),
        page_size: int = Query(
            default=10, ge=1, le=50, description="size of each page"
        ),
    ):
        self.q = q
        self.title = title
        self.company = company
        self.sort_by = sort_by
        self.order = order
        self.page = page
        self.page_size = page_size

@router.get("/offer-filter-options")
def get_offer_filter_options(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
):
    def options_for(model):
        rows = db.scalars(select(model).order_by(model.name, model.id)).all()

        return [
            {
                "value": str(row.id),
                "label": row.name,
            }
            for row in rows
        ]

    return {
        "contractOptions": options_for(ContractType),
        "skillOptions": options_for(Skill),
        "experienceOptions": options_for(Experience),
    }

@router.get("/locations")
def search_locations(
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    q: str = Query(default="", max_length=100),
):
    query = q.strip()

    if len(query) < 2:
        return []

    locations = db.scalars(select(Location).where(Location.name.ilike(f"{query}%") | Location.code_postal.ilike(f"{query}%")).order_by(Location.name, Location.id).limit(30)).all()

    return [
        {
            "value": str(location.id),
            "label": (
                f"{location.name} — "
                f"{location.code_postal or location.department_code}"
            ),
        }
        for location in locations
    ]

@router.get("/offers-admin", response_model=PageResponse[JobOfferOut])
def get_offers_admin(
    filters: Annotated[JobOffersFilters, Depends()],
    user: Annotated[User, Depends(get_current_admin_staff_user)],
    db: Annotated[Session, Depends(get_db)],
    mode: Literal["pending", "archived"] = Query(default="pending"),
):
    if mode == "archived":
        stmt = select(JobOffer).where(JobOffer.active.is_(False))
    else:
        stmt = select(JobOffer).where( JobOffer.active.is_(True),JobOffer.is_confirmed.is_(False))

    if filters.q:
        term = f"%{filters.q}"
        stmt = stmt.where(JobOffer.title.ilike(term) | JobOffer.description.ilike(term))

    if filters.company:
        stmt = stmt.where(JobOffer.company.ilike(f"%{filters.company}"))

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_items = db.scalar(count_stmt) or 0

    sort_column = getattr(JobOffer, filters.sort_by)
    if filters.order == "desc":
        stmt = stmt.order_by(sort_column.desc())
    else:
        stmt = stmt.order_by(sort_column.asc())

    offset = (filters.page - 1) * filters.page_size
    stmt = stmt.offset(offset).limit(filters.page_size)

    offers = db.scalars(stmt.options(*job_offer_out_options())).all()

    total_pages = math.ceil(total_items / filters.page_size) if total_items > 0 else 1

    return {
        "items": offers,
        "total": total_items,
        "page": filters.page,
        "page_size": filters.page_size,
        "total_pages": total_pages,
    }
