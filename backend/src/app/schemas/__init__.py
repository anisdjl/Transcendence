"""
Schemas init.
"""

from datetime import date
from typing import Annotated, TypeAlias

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.offers import JobOfferIn, JobOfferOut

ShortText: TypeAlias =  Annotated[str, Field(min_length=1, max_length=120)]
LongText: TypeAlias =  Annotated[str, Field(max_length=1000)]

class _Period(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')

    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def check_dates(self):
        _check_dates(self.start_date, self.end_date)
        return self


def _check_dates(start_date: date | None, end_date: date | None) -> None:
    if start_date and end_date and start_date > end_date:
        raise ValueError("start_date must be before end_date")

__all__ = ("JobOfferIn", "JobOfferOut", "LongText", "ShortText", "_check_dates", "_Period")