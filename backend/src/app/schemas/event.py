"""
Event Schemas for validation.

Events are not stored: each one moves the (student, offer) interaction
to a new state.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

InteractionType = Literal[
    "click_job",
    "view_job",
    "save_job",
    "unsave_job",
    "click_apply",
    "confirm_apply",
    "mask_job",
]


class EventIn(BaseModel):
    """An action of the current student on an offer."""

    job_offer_id: int
    event_type: EventType
    # Time spent on the offer page, only for view_job
    dwell_time_seconds: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def check_dwell_time(self) -> "EventIn":
        if (self.event_type == "view_job") != (self.dwell_time_seconds is not None):
            raise ValueError(
                "dwell_time_seconds is required for view_job\
 and forbidden for the other events"
            )
        return self


class InteractionOut(BaseModel):
    """State of the (student, offer) pair after an event."""

    model_config = ConfigDict(from_attributes=True)

    job_offer_id: int
    score: float
    clicked_at: datetime | None = None
    viewed_10s_at: datetime | None = None
    saved_at: datetime | None = None
    site_visited_at: datetime | None = None
    applied_at: datetime | None = None
    masked_at: datetime | None = None
    updated_at: datetime
