from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class PlaceCreate(BaseModel):
    destination_id: int = Field(gt=0)
    name: str = Field(min_length=1, max_length=180)
    category: str = Field(min_length=1, max_length=100)

    description: str | None = None
    address: str | None = Field(default=None, max_length=300)

    latitude: float | None = None
    longitude: float | None = None

    entry_fee: Decimal | None = Field(default=None, ge=0)
    currency: str = Field(default="INR", max_length=10)

    best_time_to_visit: str | None = Field(
        default=None,
        max_length=150,
    )

    estimated_visit_hours: Decimal | None = Field(
        default=None,
        gt=0,
    )

    source: str | None = Field(default=None, max_length=100)
    source_url: str | None = Field(default=None, max_length=500)

    is_active: bool = True

    model_config = ConfigDict(str_strip_whitespace=True)


class PlaceUpdate(BaseModel):
    destination_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=1, max_length=180)
    category: str | None = Field(default=None, min_length=1, max_length=100)

    description: str | None = None
    address: str | None = Field(default=None, max_length=300)

    latitude: float | None = None
    longitude: float | None = None

    entry_fee: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, max_length=10)

    best_time_to_visit: str | None = Field(
        default=None,
        max_length=150,
    )

    estimated_visit_hours: Decimal | None = Field(
        default=None,
        gt=0,
    )

    source: str | None = Field(default=None, max_length=100)
    source_url: str | None = Field(default=None, max_length=500)

    is_active: bool | None = None

    model_config = ConfigDict(str_strip_whitespace=True)


class PlaceResponse(BaseModel):
    id: int
    destination_id: int
    name: str
    category: str

    description: str | None
    address: str | None

    latitude: float | None
    longitude: float | None

    entry_fee: Decimal | None
    currency: str

    best_time_to_visit: str | None
    estimated_visit_hours: Decimal | None

    source: str | None
    source_url: str | None

    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
