"""
Users pydantic contract.
"""

from decimal import Decimal
from pydantic import BaseModel, EmailStr, Field, ConfigDict

# Student Profile

class StudentIn(BaseModel):
    first_name: str
    last_name: str
    # user_id: int
    cv_file: str | None = None
    phone: str | None = None # Verification ?
    bio: str | None = None
    cursus: bool
    level: Decimal = Field(..., max_digits=2, decimal_places=2)



class StudentUpdate(BaseModel):
    phone: str | None = None
    bio: str | None = None
    campus: str | None = Field(default=None, min_length=1)


class StudentOut(BaseModel):
    first_name: str
    last_name: str
    campus: str
    level: float
    cursus: bool
    phone: str | None = None
    bio: str | None = None

    model_config = ConfigDict(from_attributes=True)

# User

class UserIn(BaseModel):
    pass


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    student_update: StudentUpdate | None = None

class UserOut(BaseModel):
    id: int
    login: str
    email: EmailStr
    role: str
    status: str
    student_profile: StudentOut | None = None

    model_config = ConfigDict(from_attributes=True)



