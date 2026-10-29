from datetime import date
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas import LongText, ShortText, _check_dates, _Period


class WorkExperienceIn(_Period):
    title: ShortText
    organization: ShortText | None = None
    description: LongText | None = None


class WorkExperienceUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')

    title: ShortText | None = None
    organization: ShortText | None = None
    description: LongText | None = None
    start_date: date | None = None
    end_date: date | None = None


class WorkExperienceOut(WorkExperienceIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
