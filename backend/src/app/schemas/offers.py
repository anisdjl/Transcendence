"""
pydantic contracts for HTTP requests check.
"""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    model_validator,
)

from app.schemas.interaction import (
    StudentOfferInteractionOut,
)
from app.schemas.student_contract_type import ContractTypeOut
from app.schemas.student_skill import SkillOut

# from app.schemas.skill import JobSkill

# Date Validators


def check_date_g_now(date: datetime | None) -> datetime | None:
    if date is None:
        return date
    if date <= datetime.now(date.tzinfo):
        raise ValueError(
            "The date time must be after the current date time."
        )
    return date


def check_date_le_now(date: datetime | None) -> datetime | None:
    if date is None:
        return date
    if date > datetime.now(date.tzinfo):
        raise ValueError(
            "The date time must be less\
 or equal to current date time."
        )
    return date


# Helper Classes

class CompanyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    url_website: str | None = None
    url_logo: str | None = None


class LocationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code_postal: str | None = None
    department_code: str
    latitude: float | None = None
    longitude: float | None = None


class JobRoleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name: str


class EXperienceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    min_years: int | None = None
    max_years: int | None = None


class JobSkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill: SkillOut
    is_necessary: bool

# Pydantic Model for JobOfferIn


class JobOfferIn(BaseModel):
    """
    Data that a user (student or staff) sends to submit a new offer.

    The server sets: submitted_by_user_id, is_confirmed, active,
    published_at, closed_at, created_at, updated_at.
    """
    model_config = ConfigDict(extra='forbid', str_strip_withespace=True)

    # A mettre ici ?
    company_id: int
    location_id: int | None = None
    job_role_id: int | None = None  # c'est quoi?
    contract_type_id: int | None = None  # lie a student contract type ?
    experience_id: int | None = None  # peut etre pas utile?

    title: Annotated[str, Field(min_length=1, max_length=120)]
    description: Annotated[str, Field(min_length=1, max_length=2000)]
    remote_level:  Literal[0, 1, 2] | None = None
    application_url: HttpUrl
    start_date: Annotated[datetime, AfterValidator(check_date_g_now)]
    salary_min: Annotated[int | None, Field(ge=0)] = None
    salary_max: Annotated[int | None, Field(ge=0)] = None
    expires_at: Annotated[AwareDatetime | None, AfterValidator(check_date_g_now)] = None
    skill_ids: list[int] = []
    # import_data: C'est quoi ?
    # experience: ExperienceOut  # ?
    location: LocationOut

    # Validators:
    # check: start_date > now ?
    # check: published_at <= now
    # check: updated_at >= created_at
    # check updated_at <= now
    # expires_at ? closed_at ?
    # check salary_min <= salary_max

    @model_validator(mode="after")
    def check_salary_range(self) -> "JobOfferIn":
        if (
            self.salary_min is not None
            and self.salary_max is not None
            and self.salary_max < self.salary_min
        ):
            raise ValueError("salary_max must be greater than or equal to salary_min")
        return self


# Pydantic Model for JobOfferUpdate


class JobOfferUpdate(BaseModel):
    """
    Model used when a staff member review an offer and modifies it.
    """

    model_config = ConfigDict(extra="forbid")

    is_confirmed: bool


# Pydantic Models for JobOfferOut:

class JobOfferOut(BaseModel):
    """
    Common base JobOfferOut class for students and staff members.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    remote_level: Literal[0, 1, 2] | None = None  # 0, 1 ou 2
    application_url: str
    start_date: datetime
    salary_min: int | None = None
    salary_max: int | None = None
    active: bool
    published_at: datetime
    expires_at: datetime | None = None
    closed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    company: CompanyOut
    location: LocationOut | None = None
    contract_type: ContractTypeOut | None = None
    job_role: JobRoleOut | None = None
    experience: EXperienceOut | None = None
    skills: list[JobSkillOut] = []
    # import_data: C'est quoi ?


class JobOfferOutStaff(JobOfferOut):
    """
    An offer that a staff member can see:
    - has access to the user who submitted it
    - has access to all interactions related to offers
    - has access to is_confirmed boolean
    """

    model_config = ConfigDict(from_attributes=True)

    submitted_by_user_id: int
    is_confirmed: bool
    interactions: list[StudentOfferInteractionOut] | None = None


class JobOfferOutStudent(JobOfferOut):
    """
    An offer as returned by the API, read from a JobOffer row.

    Types mirror models/job.py exactly and there are no validators: this
    schema describes data already in the DB, so a stricter rule here could
    only turn an existing row into a 500 error.
    """
