"""
pydantic contracts for HTTP requests check.
"""

from datetime import date, datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, Field, model_validator


class ContractType(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=120)


class Company(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=120)
    url_website: str
    job_offers: list['JobOfferResponse']


class Skill(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=120)
    slug: str


class JobSkill(BaseModel):
    job_offer_id: int
    skill_id: int
    is_necessary: bool = False
    job_offer: 'JobOfferResponse'


def check_date_le_now(date: datetime):
    now = datetime.now()
    if date >= now:
        raise ValueError(
            "The date time must be less\
 or equal to current date time."
        )


class JobOfferCreate(BaseModel):
    """
    Should I create embeddings here with a before validator ?
    """
    company_id: int
    submitted_by_user_id: int
    source_id: int
    external_id: int

    # Mandatory
    title: str = Field(min_length=1, max_length=120)
    company: Company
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
    id: int
    company_id: int
    submitted_by_user_id: int
    source_id: int
    external_id: int

    # Mandatory
    title: str = Field(min_length=1, max_length=120)
    company: Company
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
