"""
pydantic contracts for HTTP requests check.
"""

from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator, HttpUrl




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
    job_offer: "JobOfferOut"


class LocationOut(BaseModel):
    """
    A completer
    """
    pass


# A deplacer dans schemas/student.py

class StudentProfileUpdate(BaseModel):
    """
    Pydantic Model for to update a student profile.

    No _in: a student profile should be created with empty or default values when a student user registers.

    Only student can update a student profile.
    """


class StudentProfileOut(BaseModel):
    """
    Pydantic Model for to pass to the frontend.
    """


# A deplacer dans schemas/interaction.py

class StudentOfferInteractionUpdate(BaseModel):
    """
    Pydantic model receives when an interaction is made.

    No _in: ther is only one patch.

    Update the interaction if it exists, create if not.
    """
    job_offer_id: int
    clicked_at: Annotated[datetime | None, Field(AfterValidator(check_date_le_now))]
    viewed_10s_at: Annotated[datetime | None, Field(AfterValidator(check_date_le_now))]
    saved_at: Annotated[datetime | None, Field(AfterValidator(check_date_le_now))]
    site_visited_at: Annotated[datetime | None, Field(AfterValidator(check_date_le_now))]
    applied_at: Annotated[datetime | None, Field(AfterValidator(check_date_le_now))]
    maksed_at: Annotated[datetime | None, Field(AfterValidator(check_date_le_now))]

class StudentOfferInteractionOut(BaseModel):
    """
    Reserved to the staff.
    """
    model_config = ConfigDict(from_attributes=True)

    student_id: int
    job_offer_id: int
    score: float
    clicked_at: datetime | None = None
    viewed_10s_at: datetime | None = None
    saved_at: datetime | None = None
    site_visited_at: datetime | None = None
    applied_at: datetime | None = None
    masked_at: datetime | None = None
    updated_at: datetime | None = None
    student_profile: StudentProfileOut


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
    model_config = ConfigDict(extra='forbid')

    is_confirmed: bool


# Pydantic Models for JobOfferOut:

class JobOfferOut(BaseModel):
    """
    Common base JobOfferOut class for students and staff members.
    """
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    location_id: int | None = None
    job_role_id: int | None = None  # c'est quoi?
    contract_type_id: int | None = None  # lie a student contract type ?
    experience_id: int | None = None  # peut etre pas utile?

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
    company: CompanySummary
    # import_data: C'est quoi ?
    # experience: ExperienceOut  # ?
    location: LocationOut 
    skills: list[JobSkill]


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
