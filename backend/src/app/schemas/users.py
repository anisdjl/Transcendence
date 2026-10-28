"""
Users pydantic contract.
"""

from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from app.schemas.student import StudentProfileUpdate

# Skill


class SkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    # from_attributes=True permet d'accepter des objets (ex: provenant d'une db), pas seulement des dict ou du JSON

    id: int
    name: str
    slug: str


class StudentSkillOut(BaseModel):
    """
    Read from a StudentSkill row: StudentProfile.skills[i]
    """

    model_config = ConfigDict(from_attributes=True)

    skill: SkillOut


# Student Profile

# StudentIn -> Un profil etudiant sera cree au moment du premier enregistrement/de la creation, de son user associe (s'il s agit d un eleve et non pas d un staff ou d un admin)


class StudentUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    phone: str | None = None
    bio: str | None = None
    level: Annotated[Decimal, Field(max_digits=4, decimal_places=2, ge=0)] | None = None
    cursus: bool | None = None
    campus: str | None = None
    cv_file: str | None = None
    # desired_roles ? min_salary ? accepted_remote_levels ? contract_types? location preferences ? work xp ? education ?
    skill_ids: list[int] | None = None


class StudentOut(BaseModel):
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
    desired_roles: list[str]
    min_salary: int | None = None
    accepted_remote_levels: list[int]
    # contract_types ?
    # location_preferences ?
    # work_experiences ?
    # education ?
    skills: list[StudentSkillOut]
    created_at: datetime
    updated_at: datetime


# User

# UserIn -> un user sera cree au moment de son premier enregistrement via register


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    student_update: StudentProfileUpdate | None = None
    # login ? 
    # password ? The user should be able to change its password


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    login: str
    email: EmailStr
    role: str
    # password_hash, a2f, is_a2f_enabled ?
    status: str
    student_profile: StudentOut | None = None
    created_at: datetime
    updated_at: datetime
