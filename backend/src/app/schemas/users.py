"""
Users pydantic contract.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field

from app.schemas.student import StudentProfileOut, StudentProfileUpdate


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr | None = None
    student_update: StudentProfileUpdate | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    profile_picture: str | None = Field(default=None, exclude=True)
    login: str
    email: EmailStr
    role: str
    status: str
    student_profile: StudentProfileOut | None = None
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def profile_picture_url(self) -> str | None:
        if self.profile_picture is None:
            return None
        return f"/api/profile-picture/{self.id}?v={self.profile_picture}"

    is_a2f_enabled:bool
    has_password: bool
