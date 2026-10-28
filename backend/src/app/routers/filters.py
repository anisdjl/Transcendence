from fastapi import APIRouter, HTTPException, status, Depends, Cookie, Response, Request, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import Generic, TypeVar, Literal
from ..models import JobOffer
from ..database import get_db
from .auth import get_current_user
from ..models.user import User


router = APIRouter(prefix="/api", tags=["offers"])

T = TypeVar("T") # allow us to receive genereic data, it's the equivalent of the templates in c++

class PageResponse(BaseModel, Generic[T]): # we do this in case we want to make pagination for users etc    
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int

class JobOffersFilters:
    def __init__(
        self,
        #filtres
        q: str | None = Query(default=None, description="search by key word"),
        title: str | None = Query(default=None, description="search in the titles "),
        company: str | None = Query(default=None, description="name of the company"),
        is_validated: bool | None = Query(default=None, description="status of the validation"),

        # sorted by
        sort_by: Literal["created_at", "title", "company"] = Query(default="created_at"),
        order: Literal["asc", "desc"] = Query(default="desc"),

        #pagination
        page: int = Query(default=1, ge=1, description="number of the page"),
        page_size: int = Query(default=10, ge=1, le=50, description="size of each page"),
    ):
        self.q = q
        self.title = title
        self.company = company
        self.is_validated = is_validated
        self.sort_by = sort_by
        self.order = order
        self.page
        self.page_size

@router.get("/offers", response_model=PageResponse)
def get_offers(filters: Annotated[JobOffersFilters, Depends()], user: Annotated[User, Depends()], db: Annotated[Session, get_db]):
    