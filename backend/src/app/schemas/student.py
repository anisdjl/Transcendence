"""
Pydantic schemas for StudentProfile.

- no IN: a student profile is created on the backend side when the user registers
- Update: a student profile can be updated
- Out: a student profile can be sent to the frontend
"""

from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field
from pydantic_extra_types.phone_numbers import PhoneNumber

from app.models import RemoteLevelEnum
from app.schemas.common import ShortText
from app.schemas.student_contract_type import StudentContractTypeOut
from app.schemas.student_education import EducationOut
from app.schemas.student_location import LocationPreferenceIn, LocationPreferenceOut
from app.schemas.student_skill import StudentSkillOut
from app.schemas.student_work_experience import (
    WorkExperienceOut,
)
from app.schemas.game import StudentGamificationOut

# -------------------------------------------------------------- #
# Pydantic schemas: update
# -------------------------------------------------------------- #


class StudentProfileUpdate(BaseModel):
    """
    Pydantic Model for to update a student profile.

    No _in: a student profile should be created with empty or default values when a student user registers.

    Only student can update a student profile.
    """

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    # Filled at register and editable. Cannot be Null.
    first_name: ShortText | None = None
    last_name: ShortText | None = None

    # Can be cleared with null
    phone: PhoneNumber | None = None
    bio: Annotated[str | None, Field(max_length=500)] = None
    cv_file: str | None = None
    min_salary: Annotated[int | None, Field(ge=0)] = None

    # Lists: never null, [] to empty them
    desired_roles: list[ShortText] | None = None
    accepted_remote_levels: list[RemoteLevelEnum] | None = None
    skill_ids: list[int] | None = None
    contract_type_ids: list[int] | None = None
    location_preferences: list[LocationPreferenceIn] | None = None

    # 42. Cannot be modified by a student
    # level: Annotated[Decimal | None, Field(max_digits=4, decimal_places=2)]
    # cursus: bool | None = None
    # campus
    # A completer


# -------------------------------------------------------------- #
# Pydantic schemas: out
# -------------------------------------------------------------- #


class StudentProfileOut(BaseModel):
    """
    Pydantic Model for to pass to the frontend.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    first_name: str
    last_name: str
    phone: str | None = None
    bio: str | None = None
    level: Decimal
    cursus: bool
    campus: str
    cv_file: str | None = None
    desired_roles: list[str] | None = None
    min_salary: int | None = None
    accepted_remote_levels: list[int]

    contract_types: list[StudentContractTypeOut]
    location_preferences: list[LocationPreferenceOut]
    work_experiences: list[WorkExperienceOut]
    education: list[EducationOut]
    skills: list[StudentSkillOut]
    nb_interactions: int
    created_at: datetime
    updated_at: datetime
    student_gamification: StudentGamificationOut | None = Field(
        default=None, 
        validation_alias="gamification"
    )