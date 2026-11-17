"""
Pydantic schemas for friendship.
"""

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import AliasPath, BaseModel, ConfigDict, Field, computed_field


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
    user_id: int
    picture: str | None = Field(
        default=None,
        validation_alias=AliasPath("user", "profile_picture"),
        exclude=True,
    )
    login: str = Field(validation_alias=AliasPath("user", "login"))
    role: str = Field(validation_alias=AliasPath("user", "role"))
    first_name: str
    last_name: str
    bio: str | None = None
    campus: str
    # Lets the frontend know which schema it received.
    is_friend: Literal[False] = False
    # Infos about the badges, xp for the leaderboard

    @computed_field
    @property
    def profile_picture_url(self) -> str | None:
        if self.picture is None:
            return None
        return f"/api/profile-picture/{self.user_id}?v={self.picture}"


class StudentFriendOut(BaseModel):
    """
    Defines the profile student infos that its friends can see.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    picture: str | None = Field(
        default=None,
        validation_alias=AliasPath("user", "profile_picture"),
        exclude=True,
    )
    login: str = Field(validation_alias=AliasPath("user", "login"))
    role: str = Field(validation_alias=AliasPath("user", "role"))
    first_name: str
    last_name: str
    bio: str | None = None
    level: Decimal
    campus: str
    # Not stored in db: filled by the route from the presence registry.
    status: Literal["online", "offline"] = "offline"
    is_friend: Literal[True] = True
    # Infos about the badges, xp for the leaderboard

    @computed_field
    @property
    def profile_picture_url(self) -> str | None:
        if self.picture is None:
            return None
        return f"/api/profile-picture/{self.user_id}?v={self.picture}"
