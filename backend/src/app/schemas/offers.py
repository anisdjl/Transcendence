"""
pydantic contracts for HTTP requests check.
"""

from datetime import date, datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator


class ContractType(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=120)


class CompanySummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    url_website: str | None = None


class Skill(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=120)
    slug: str


class JobSkill(BaseModel):
    job_offer_id: int
    skill_id: int
    is_necessary: bool = False
    job_offer: "JobOfferResponse"


def check_date_le_now(date: datetime | None) -> datetime | None:
    # Optional fields reach AfterValidators as None too.
    if date is None:
        return date
    # now(date.tzinfo) is naive for a naive date and aware for an aware one:
    # Python refuses to compare the two kinds.
    if date > datetime.now(date.tzinfo):
        raise ValueError(
            "The date time must be less\
 or equal to current date time."
        )
    return date



class JobOfferCreate(BaseModel):
    """
    Fields a client may send to create an offer.

    Optionality mirrors models/job.py: nullable columns are optional here.
    id, created_at and updated_at are left out: the DB generates them, and
    sending None would override the server default with NULL.
    """

    company_id: int
    source_id: int
    title: str = Field(min_length=1, max_length=120)
    status: str = Field(default="draft", examples=["draft", "published"])

    # Optional
    submitted_by_user_id: int | None = None
    external_id: str | None = None
    description: str | None = Field(default=None, min_length=1, max_length=5000)
    job_role_id: int | None = None
    sector_id: int | None = None
    contract_type_id: int | None = None
    remote_level: int | None = None
    application_url: str | None = None
    start_date: date | None = None
    salary_min: int | None = Field(default=None, ge=0)
    salary_max: int | None = Field(default=None, ge=0)
    published_at: Annotated[datetime | None, AfterValidator(check_date_le_now)] = None
    skill_ids: list[int] = []

    # Custom Constraints
    @model_validator(mode="after")
    def check_fields(self) -> "JobOfferCreate":
        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_max < self.salary_min
        ):
            raise ValueError(
                "Salary Max should be greater or\
 equal to Salary Min"
            )
        return self


class JobOfferResponse(BaseModel):
    """
    An offer as returned by the API, read from a JobOffer row.

    Types mirror models/job.py exactly and there are no validators: this
    schema describes data already in the DB, so a stricter rule here could
    only turn an existing row into a 500 error.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    source_id: int
    title: str
    company: CompanySummary
    status: str
    created_at: datetime
    updated_at: datetime

    # Optional
    submitted_by_user_id: int | None = None
    external_id: str | None = None
    description: str | None = None
    job_role_id: int | None = None
    sector_id: int | None = None
    contract_type_id: int | None = None
    remote_level: int | None = None
    application_url: str | None = None
    start_date: date | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    published_at: datetime | None = None
