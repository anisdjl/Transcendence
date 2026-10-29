from datetime import date

from pydantic import BaseModel, ConfigDict

from app.schemas.common import LongText, ShortText, _Period


class EducationIn(_Period):
    title: ShortText
    school: ShortText | None = None
    degree: ShortText | None = None
    field_of_study: ShortText | None = None
    description: LongText | None = None


class EducationUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')

    title: ShortText | None = None  # never null, see NON_NULLABLE
    school: ShortText | None = None
    degree: ShortText | None = None
    field_of_study: ShortText | None = None
    description: LongText | None = None
    start_date: date | None = None
    end_date: date | None = None


class EducationOut(EducationIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
