"""
Event Schemas for validation.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class EventIn(BaseModel):
    id: int
    user_id: int
    job_offer_id: int
    created_at: datetime
    event_type: Literal[
        "click_job",
        "view_job",
        "save_job",  # un seul et check if already save ?
        "unsave_job",
        "click_apply",
        "mask_job"
        ]
    dwell_time_seconds: int = Field(default=0, ge=0)


class EventOut(BaseModel):
    id: int
    user_id: int
    job_offer_id: int
    created_at: datetime
    event_type: Literal[
        "click_job",
        "view_job",
        "save_job",  # un seul et check if already save ?
        "unsave_job",
        "click_apply",
        "mask_job"
        ]
    dwell_time_seconds: int = Field(default=0, ge=0)
