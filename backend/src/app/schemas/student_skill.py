from pydantic import BaseModel, ConfigDict


class SkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class StudentSkillOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill: SkillOut
