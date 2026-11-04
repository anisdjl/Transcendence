"""
pydantic contracts for HTTP requests check.
"""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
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
    if date < datetime.now(date.tzinfo):
        raise ValueError(
            "The date time must be less\
 or equal to current date time."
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
    Model received when a user wants to submit a new offer (staff and student).
    """

    # A mettre ici ?
    company_id: int
    location_id: int | None = None
    job_role_id: int | None = None  # c'est quoi?
    contract_type_id: int | None = None  # lie a student contract type ?
    experience_id: int | None = None  # peut etre pas utile?

    title: Annotated[str, Field(min_length=1, max_length=120)]
    description: Annotated[str, Field(min_length=1, max_length=2000)]
    remote_level: Annotated[Literal[0, 1, 2] | None, Field(default=None)]
    application_url: HttpUrl
    start_date: Annotated[datetime, AfterValidator(check_date_g_now)]
    salary_min: Annotated[int | None, Field(default=None, ge=0)]
    salary_max: Annotated[int | None, Field(default=None, ge=0)]
    active: Annotated[bool, Field(default=True)]
    published_at: Annotated[datetime, AfterValidator(check_date_le_now)]
    expires_at: datetime | None = None
    closed_at: datetime | None = None
    created_at: Annotated[datetime, AfterValidator(check_date_le_now)]
    updated_at: Annotated[datetime, AfterValidator(check_date_le_now)]
    company: CompanySummary
    # import_data: C'est quoi ?
    # experience: ExperienceOut  # ?
    location: LocationOut
    skill_ids: list[int] = []

    # Validators:
    # check: start_date > now ?
    # check: published_at <= now
    # check: updated_at >= created_at
    # check updated_at <= now
    # expires_at ? closed_at ?
    # check salary_min <= salary_max

    @model_validator(mode="after")
    def check_fields(self) -> "JobOfferIn":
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
    application_url: HttpUrl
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
