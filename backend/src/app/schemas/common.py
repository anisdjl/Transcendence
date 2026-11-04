"""
Common elements.
"""
from datetime import date, datetime, timedelta
from typing import Annotated, TypeAlias

from pydantic import BaseModel, ConfigDict, Field, model_validator

ShortText: TypeAlias =  Annotated[str, Field(min_length=1, max_length=120)]
LongText: TypeAlias =  Annotated[str, Field(max_length=1000)]

class Period(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra='forbid')

    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def check_dates(self):
        check_dates(self.start_date, self.end_date)
        return self


def check_dates(start_date: date | None, end_date: date | None) -> None:
    if start_date and end_date and start_date > end_date:
        raise ValueError("start_date must be before end_date")


# Accepted difference between the client clock and the server clock.
CLOCK_SKEW_TOLERANCE = timedelta(minutes=1)


def check_date_le_now(date: datetime | None) -> datetime | None:
    """
    Pydantic AfterValidator: the date must not be in the future.

    A date up to CLOCK_SKEW_TOLERANCE in the future is accepted.
    """
    if date is None:
        return date
    if date > datetime.now(date.tzinfo) + CLOCK_SKEW_TOLERANCE:
        raise ValueError("The date time must be less or equal to current date time.")
    return date
