
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DestinationCreate(BaseModel):
    """Schema for creating a destination."""

    city: str = Field(min_length=2, max_length=120)
    state: str | None = Field(default=None, max_length=120)
    country: str = Field(default="India", min_length=2, max_length=100)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    model_config = ConfigDict(str_strip_whitespace=True)


class DestinationUpdate(BaseModel):
    """Schema for updating a destination."""

    city: str | None = Field(default=None, min_length=2, max_length=120)
    state: str | None = Field(default=None, max_length=120)
    country: str | None = Field(default=None, min_length=2, max_length=100)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    model_config = ConfigDict(str_strip_whitespace=True)


class DestinationResponse(BaseModel):
    """Schema for returning destination information."""

    id: int
    city: str
    state: str | None
    country: str
    latitude: float | None
    longitude: float | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
