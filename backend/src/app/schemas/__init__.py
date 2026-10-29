"""
Schemas init.
"""


from typing import Annotated, TypeAlias

from pydantic import Field

from app.schemas.offers import JobOfferIn, JobOfferOut

ShortText: TypeAlias =  Annotated[str, Field(min_length=1, max_length=120)]
LongText: TypeAlias =  Annotated[str, Field(max_length=1000)]

__all__ = ("JobOfferIn", "JobOfferOut", "LongText", "ShortText")