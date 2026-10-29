"""
Users pydantic contract.
"""

from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.student import StudentProfileOut, StudentProfileUpdate

# Skill


class SkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class StudentSkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill: SkillOut


# Student Profile

# StudentIn -> Un profil etudiant sera cree au moment du premier enregistrement/de la creation, de son user associe (s'il s agit d un eleve et non pas d un staff ou d un admin)


# User

# UserIn -> un user sera cree au moment de son premier enregistrement via register


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid')

    email: EmailStr | None = None
    student_update: StudentProfileUpdate | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    login: str
    email: EmailStr
    role: str
    status: str
    student_profile: StudentProfileOut | None = None
    created_at: datetime
    updated_at: datetime
