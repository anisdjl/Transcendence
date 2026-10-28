"""
Pydantic schemas for StudentProfile.

- no IN: a student profile is created on the backend side when the user registers
- Update: a student profile can be updated
- Out: a student profile can be sent to the frontend
"""

from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic_extra_types.phone_numbers import PhoneNumber


class StudentContractType(BaseModel):
    pass

class StudentLocationPreferences(BaseModel):
    pass

class WorkExperience(BaseModel):
    pass

class Education(BaseModel):
    pass

class StudentSkill(BaseModel):
    pass


# A placer dans schemas/student.py


class StudentProfileUpdate(BaseModel):
    """
    Pydantic Model for to update a student profile.

    No _in: a student profile should be created with empty or default values when a student user registers.

    Only student can update a student profile.
    """
    model_config = ConfigDict(str_strip_whitespace=True)

    first_name: Annotated[str | None, Field(min_length=1, max_length=120)]
    last_name: Annotated[str | None, Field(min_length=1, max_length=120)]
    phone: PhoneNumber | None = None
    bio: Annotated[str | None, Field(max_length=500)]

    # 42, a student shouldn't be able to modify ?
    level: Annotated[Decimal | None, Field(max_digits=4, decimal_places=2)]
    cursus: bool | None = None

    # A completer
    cv_file: Annotated[str | None, Field()]

    desired_roles: list[str] | None = None
    min_salary: Annotated[int | None, Field(ge=0)]
    accepted_remote_levels: Literal[0, 1, 2] | None = None
    contract_types: list[StudentContractType] | None = None
    location_preferences: list[StudentLocationPreferences] | None = None
    work_experiences: list[WorkExperience] | None = None
    education: list[Education] | None = None
    skills: list[StudentSkill] | None = None

class StudentProfileOut(BaseModel):
    """
    Pydantic Model for to pass to the frontend.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    first_name: str
    last_name: str
    phone: PhoneNumber | None = None
    bio: str | None = None
    level: Decimal
    cursus: bool
    campus: str
    cv_file: str | None = None
    desired_roles: list[str] | None = None
    min_salary: int | None = None
    contract_types: list[StudentContractType] | None = None
    location_preferences: list[StudentLocationPreferences] | None = None
    work_experiences: list[WorkExperience] | None = None
    education: list[Education] | None = None
    skills: list[StudentSkill] | None = None
    created_at: datetime
    updated_at: datetime
    # interactions ? Laisser la logique au backend ?
    nb_interactions: int



