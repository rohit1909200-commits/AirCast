from datetime import date, datetime, time
from decimal import Decimal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


# ============================================================
# ITINERARY DAY SCHEMAS
# ============================================================

class ItineraryDayCreate(BaseModel):
    """Schema for creating an itinerary day."""

    trip_id: int = Field(gt=0)
    day_number: int = Field(ge=1)
    visit_date: date
    title: str | None = Field(default=None, max_length=180)
    description: str | None = Field(default=None, max_length=1000)


class ItineraryDayUpdate(BaseModel):
    """Schema for updating an itinerary day."""

    day_number: int | None = Field(default=None, ge=1)
    visit_date: date | None = None
    title: str | None = Field(default=None, max_length=180)
    description: str | None = Field(default=None, max_length=1000)


class ItineraryDayResponse(BaseModel):
    """Schema for returning itinerary day information."""

    id: int
    trip_id: int
    day_number: int
    visit_date: date
    title: str | None
    description: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ============================================================
# ITINERARY ITEM SCHEMAS
# ============================================================

class ItineraryItemCreate(BaseModel):
    """Schema for creating an activity in an itinerary day."""

    itinerary_day_id: int = Field(gt=0)
    place_id: int | None = Field(default=None, gt=0)

    activity_name: str = Field(min_length=1, max_length=180)
    description: str | None = None

    start_time: time | None = None
    end_time: time | None = None

    sequence_number: int = Field(ge=1)

    estimated_cost: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    currency: str = Field(default="INR", min_length=1, max_length=10)
    notes: str | None = None

    model_config = ConfigDict(str_strip_whitespace=True)

    @model_validator(mode="after")
    def validate_activity_times(self):
        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError("End time must be later than start time.")

        return self


class ItineraryItemUpdate(BaseModel):
    """Schema for updating an itinerary activity."""

    place_id: int | None = Field(default=None, gt=0)

    activity_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=180,
    )

    description: str | None = None

    start_time: time | None = None
    end_time: time | None = None

    sequence_number: int | None = Field(default=None, ge=1)

    estimated_cost: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    currency: str | None = Field(
        default=None,
        min_length=1,
        max_length=10,
    )

    notes: str | None = None

    model_config = ConfigDict(str_strip_whitespace=True)

    @model_validator(mode="after")
    def validate_activity_times(self):
        if (
            self.start_time is not None
            and self.end_time is not None
            and self.end_time <= self.start_time
        ):
            raise ValueError("End time must be later than start time.")

        return self


class ItineraryItemResponse(BaseModel):
    """Schema for returning itinerary activity information."""

    id: int
    itinerary_day_id: int
    place_id: int | None

    activity_name: str
    description: str | None

    start_time: time | None
    end_time: time | None

    sequence_number: int

    estimated_cost: Decimal | None
    currency: str
    notes: str | None

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
