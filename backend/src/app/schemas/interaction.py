"""
Pydantic schemas for student-offer interactions' validation.
"""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

# from app.schemas.offers import check_date_le_now
from app.schemas.student import StudentProfileOut

# A deplacer dans schemas/interaction.py

InteractionType = Literal[
    "click_job",
    "view_job",
    "save_job",
    "unsave_job",
    "click_apply",
    "confirm_apply",
    "mask_job",
]

def check_date_le_now(date: datetime | None) -> datetime | None:
    if date is None:
        return date
    if date > datetime.now(date.tzinfo):
        raise ValueError(
            "The date time must be less\
 or equal to current date time."
        )
    return date


class StudentOfferInteractionUpdate(BaseModel):
    """
    Pydantic model receives when an interaction is made.

    No _in: ther is only one patch.

    Update the interaction if it exists, create if not.
    """

    job_offer_id: int
    clicked_at: Annotated[datetime | None, Field(AfterValidator(check_date_le_now))]
    viewed_10s_at: Annotated[datetime | None, Field(AfterValidator(check_date_le_now))]
    saved_at: Annotated[datetime | None, Field(AfterValidator(check_date_le_now))]
    site_visited_at: Annotated[
        datetime | None, Field(AfterValidator(check_date_le_now))
    ]
    applied_at: Annotated[datetime | None, Field(AfterValidator(check_date_le_now))]
    maksed_at: Annotated[datetime | None, Field(AfterValidator(check_date_le_now))]


class StudentOfferInteractionOut(BaseModel):
    """
    Reserved to the staff.
    """

    model_config = ConfigDict(from_attributes=True)

    student_id: int
    job_offer_id: int
    score: float
    clicked_at: datetime | None
    viewed_10s_at: datetime | None = None
    saved_at: datetime | None = None
    site_visited_at: datetime | None = None
    applied_at: datetime | None = None
    masked_at: datetime | None = None
    updated_at: datetime | None = None
    student_profile: StudentProfileOut
