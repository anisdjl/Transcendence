"""
Pydantic schemas for friendship.
"""

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict


class FriendshipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    created_at: datetime
    updated_at: datetime
    student_a_id: int
    student_b_id: int


class StudentPublicOut(BaseModel):
    """
    Defines the profile student infos that the non-friends students can see.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    # avatar
    first_name: str
    last_name: str
    bio: str | None = None
    campus: str
    # Infos about the badges, xp for the leaderboard


class StudentFriendOut(BaseModel):
    """
    Defines the profile student infos that its friends can see.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    # avatar
    first_name: str
    last_name: str
    bio: str | None = None
    level: Decimal
    campus: str
    # Not stored in db: filled by the route from the presence registry.
    status: Literal["online", "offline"] = "offline"
    # Infos about the badges, xp for the leaderboard
