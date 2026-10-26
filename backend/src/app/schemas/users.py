"""
Users pydantic contract.
"""
from typing import Annotated
from decimal import Decimal
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from datetime import datetime
from app.models import User as UserDb, StudentSkill as StudentSkillDb, AppliedJob, SavedJob

class Skill(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=120)
    slug: str


class StudentSkill(BaseModel):
    student_id: int
    skill_id: int
     # is_necessary: bool = False
    student: "StudentOut"


# Student Profile

class StudentIn(BaseModel):
    first_name: str
    last_name: str
    # user_id: int
    cv_file: str | None = None
    phone: str | None = None # Verification ?
    bio: str | None = None
    cursus: bool
    level: Decimal = Field(..., max_digits=2, decimal_places=2)
    campus: str | None = Field(default=None, min_length=1)   
    created_at: datetime
    updated_at: datetime
    user: UserDb
    skills_ids: list[StudentSkill]
    saved_jobs: list[SavedJob] | None = None
    applied_jobs: list[AppliedJob] | None = None
    nb_interactions: int = 0 # here ?
    
    # Validator on update >= create

class StudentUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    cv_file: str | None = None
    phone: str | None = None # Verification ?
    bio: str | None = None
    cursus: bool | None = None
    level: Annotated[Decimal, Field(..., max_digits=2, decimal_places=2)] |None = None
    campus: str | None = Field(default=None, min_length=1)
    skills_ids: list[StudentSkill] | None = None
    # Should they be in StudentUpdate ?
    saved_jobs: list[SavedJob] | None = None
    applied_jobs: list[AppliedJob] | None = None


class StudentOut(BaseModel):
    id: int
    first_name: str
    last_name: str
    user_id: int
    cv_file: str | None = None
    phone: str | None = None # Verification ?
    bio: str | None = None
    cursus: bool
    level: Decimal
    campus: str | None = None
    created_at: datetime
    updated_at: datetime
    user: UserDb
    skills_ids: list[StudentSkill]
    saved_jobs: list[SavedJob] | None = None
    applied_jobs: list[AppliedJob] | None = None
    nb_interactions: int = 0

    model_config = ConfigDict(
        from_attributes=True,
        strict=True,
        extra='forbid',
        defer_build=True
        )

# User

class UserIn(BaseModel):
    pass


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    student_update: StudentUpdate | None = None

class UserOut(BaseModel):
    id: int
    login: str
    email: EmailStr
    role: str
    status: str
    student_profile: StudentOut | None = None

    model_config = ConfigDict(
        from_attributes=True,
        strict=True,
        extra='forbid',
        defer_build=True
        )
    
