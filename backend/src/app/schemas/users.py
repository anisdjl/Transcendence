"""
Users pydantic contract.
"""

from pydantic import BaseModel


class user(BaseModel):
    name: str
