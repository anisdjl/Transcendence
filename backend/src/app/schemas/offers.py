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


def check_date_le_now(date: datetime):
    now = datetime.now()
    if date >= now:
        raise ValueError(
            "The date time must be less\
 or equal to current date time."
        )


class JobOfferCreate(BaseModel):
    company_id: int
    submitted_by_user_id: int
    source_id: int
    external_id: int

    # Mandatory
    title: str = Field(min_length=1, max_length=120)
    company: CompanySummary
    description: str = Field(min_length=1, max_length=5000)
    job_role_id: int  # ?
    sector_id: int
    contract_type_id: int
    application_url: str
    start_date: date
    salary_min: int = Field(default=0, ge=0)
    # Qu est ce qu on met dans status ?
    status: str = Field(examples=["active", "inactive"])
    published_at: Annotated[datetime, AfterValidator(check_date_le_now)]
    created_at: Annotated[datetime, AfterValidator(check_date_le_now)]
    updated_at: Annotated[datetime, AfterValidator(check_date_le_now)]

    # Optional
    remote_level: int | None = None  # optional
    salary_max: int = Field(default=None, gt=salary_min)

    # Custom Constraints
    @model_validator(mode="after")
    def check_date_order(self) -> 'JobOfferResponse':
        if self.published_at > self.updated_at:
            raise ValueError(
                "Updating date should be greater\
 or equal to publish date"
            )
        if self.created_at > self.updated_at:
            raise ValueError(
                "Updating date should be greater\
 or equal to create date"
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
