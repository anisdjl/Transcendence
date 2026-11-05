"""
Pydantic schemas for friendship.
"""
from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field
from pydantic_extra_types.phone_numbers import PhoneNumber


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
    # online status
    # Infos about the badges, xp for the leaderboard
