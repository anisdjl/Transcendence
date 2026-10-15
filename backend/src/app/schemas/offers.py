"""
pydantic contracts for HTTP requests check.
"""

from pydantic import BaseModel


class JobOffer(BaseModel):
    title: str

