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
from ..schemas.offers import JobOfferOut
from ..services.offers import job_offer_out_options
from .admin import get_current_admin_staff_user
from .auth import get_current_user

router = APIRouter(tags=["offers"])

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

@router.get("/offers", response_model=PageResponse[JobOfferOut])
def get_offers(
    filters: Annotated[JobOffersFilters, Depends()],
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
    contract_type_ids: list[int] | None = Query(default=None),
    location_ids: list[int] | None = Query(default=None),
    skill_ids: list[int] | None = Query(default=None),
    experience_ids: list[int] | None = Query(default=None),
):
    stmt = select(JobOffer).join(Company).where(JobOffer.is_confirmed == True)

    if filters.q and filters.q.strip():
        term = f"%{filters.q.strip()}%"
        stmt = stmt.where(JobOffer.title.ilike(term) | JobOffer.description.ilike(term) | Company.name.ilike(term) | JobOffer.skills.any(JobSkill.skill.has(Skill.name.ilike(term))))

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

    sort_column = getattr(JobOffer, filters.sort_by)
    
    if filters.order == "desc":
        stmt = stmt.order_by(sort_column.desc())
    else:
        stmt = stmt.order_by(sort_column.asc())

    stmt = stmt.order_by(JobOffer.id.asc())
    offset = (filters.page - 1) * filters.page_size
    stmt = stmt.offset(offset).limit(filters.page_size)

    offers = db.scalars(stmt).all()

    total_pages = math.ceil(total_items / filters.page_size) if total_items > 0 else 1

    return {
        "items": offers,
        "total": total_items,
        "page": filters.page,
        "page_size": filters.page_size,
        "total_pages": total_pages,
    }


@router.get("/offers-admin", response_model=PageResponse)
def get_offers_admin(
    filters: Annotated[JobOffersFilters, Depends()],
    user: Annotated[User, Depends(get_current_admin_staff_user)],
    db: Annotated[Session, Depends(get_db)],
):
    stmt = select(JobOffer).where(JobOffer.is_confirmed == False)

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

    offers = db.scalars(stmt).all()

    total_pages = math.ceil(total_items / filters.page_size) if total_items > 0 else 1

    return {
        "items": offers,
        "total": total_items,
        "page": filters.page,
        "page_size": filters.page_size,
        "total_pages": total_pages,
    }


@router.get("/offers-admin", response_model=PageResponse[JobOfferOutStaff],)
def get_offers_admin(
    filters: Annotated[JobOffersFilters, Depends()],
    user: Annotated[User, Depends(get_current_admin_staff_user)],
    db: Annotated[Session, Depends(get_db)],
):
    stmt = select(JobOffer).where(JobOffer.is_confirmed == False, JobOffer.active == True)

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

    offers = db.scalars(stmt).all()

    total_pages = math.ceil(total_items / filters.page_size) if total_items > 0 else 1

    return {
        "items": offers,
        "total": total_items,
        "page": filters.page,
        "page_size": filters.page_size,
        "total_pages": total_pages,
    }
