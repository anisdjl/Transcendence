"""
Users pydantic contract.
"""

from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.schemas.student import StudentProfileOut, StudentProfileUpdate


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid')

    email: EmailStr | None = None
    student_update: StudentProfileUpdate | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    login: str
    email: EmailStr
    role: str
    status: str
    student_profile: StudentProfileOut | None = None
    created_at: datetime
    updated_at: datetime
