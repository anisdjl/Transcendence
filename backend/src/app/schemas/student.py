"""
Pydantic schemas for StudentProfile.

- no IN: a student profile is created on the backend side when the user registers
- Update: a student profile can be updated
- Out: a student profile can be sent to the frontend
"""

from pydantic import BaseModel, ConfigDict

# A deplacer dans schemas/student.py

class StudentProfileUpdate(BaseModel):
    """
    Pydantic Model for to update a student profile.

    No _in: a student profile should be created with empty or default values when a student user registers.

    Only student can update a student profile.
    """


class StudentProfileOut(BaseModel):
    """
    Pydantic Model for to pass to the frontend.
    """
    model_config = ConfigDict(from_attributes=True)



