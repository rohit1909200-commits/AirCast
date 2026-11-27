from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class AccommodationCreate(BaseModel):
    destination_id: int = Field(gt=0)
    name: str = Field(min_length=1, max_length=180)
    accommodation_type: str = Field(min_length=1, max_length=80)

    description: str | None = None
    address: str | None = Field(default=None, max_length=300)

    latitude: float | None = None
    longitude: float | None = None

    price_per_night: Decimal | None = Field(default=None, ge=0)
    currency: str = Field(default="INR", max_length=10)

    rating: Decimal | None = Field(default=None, ge=0, le=5)

    contact_number: str | None = Field(default=None, max_length=30)
    booking_url: str | None = Field(default=None, max_length=500)

    source: str | None = Field(default=None, max_length=100)

    is_active: bool = True

    model_config = ConfigDict(str_strip_whitespace=True)


class AccommodationUpdate(BaseModel):
    destination_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=1, max_length=180)
    accommodation_type: str | None = Field(
        default=None,
        min_length=1,
        max_length=80,
    )

    description: str | None = None
    address: str | None = Field(default=None, max_length=300)

    latitude: float | None = None
    longitude: float | None = None

    price_per_night: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, max_length=10)

    rating: Decimal | None = Field(default=None, ge=0, le=5)

    contact_number: str | None = Field(default=None, max_length=30)
    booking_url: str | None = Field(default=None, max_length=500)

    source: str | None = Field(default=None, max_length=100)

    is_active: bool | None = None

    model_config = ConfigDict(str_strip_whitespace=True)


class AccommodationResponse(BaseModel):
    id: int
    destination_id: int
    name: str
    accommodation_type: str

    description: str | None
    address: str | None

    latitude: float | None
    longitude: float | None

    price_per_night: Decimal | None
    currency: str

    rating: Decimal | None

    contact_number: str | None
    booking_url: str | None

    source: str | None

    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
