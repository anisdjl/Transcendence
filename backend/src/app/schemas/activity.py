"""
Activity schemas.
"""

from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field


class FriendActivityStatus(BaseModel):
    friend_id: int
    status: Literal["offline", "online"]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    type: Literal["status"] = "status"


class FriendsSnapshot(BaseModel):
    type: Literal["snapshot"] = "snapshot"
    online: list[int]
