"""
Pydantic schemas for student-offer interactions' validation.
"""

from datetime import datetime, timedelta
from typing import Annotated

from pydantic import AfterValidator, AwareDatetime, BaseModel, ConfigDict

from app.schemas.common import check_date_le_now
from app.schemas.student import StudentProfileOut

InteractionDate = Annotated[AwareDatetime | None, AfterValidator(check_date_le_now)]

InteractionDate = Annotated[AwareDatetime | None, AfterValidator(check_date_le_now)]


class StudentOfferInteractionUpdate(BaseModel):
    """
    Pydantic model receives when an interaction is made.

    No _in: ther is only one patch.

    Update the interaction if it exists, create if not.
    """

    job_offer_id: int
    clicked_at: InteractionDate = None
    viewed_10s_at: InteractionDate = None
    saved_at: InteractionDate = None
    site_visited_at: InteractionDate = None
    applied_at: InteractionDate = None
    masked_at: InteractionDate = None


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
