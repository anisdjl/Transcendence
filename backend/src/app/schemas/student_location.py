from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class LocationPreferenceIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    country_code: Annotated[str, Field(pattern=r"^[A-Z]{2}$")]  # ISO 3166-1
    region_code: str | None = None
    department_code: str | None = None
    location_id: int | None = None


class LocationPreferenceOut(LocationPreferenceIn):
    model_config = ConfigDict(from_attributes=True)

    id: int
