"""
Pydantic schemas for skill validations.
"""

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.offers import JobOfferOut


class Skill(BaseModel):
    id: int
    name: str = Field(min_length=1, max_length=120)
    slug: str


class JobSkill(BaseModel):
    job_offer_id: int
    skill_id: int
    is_necessary: bool = False
    job_offer: "JobOfferOut"


class SkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class StudentSkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill: SkillOut

