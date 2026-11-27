
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


TravelStyle = Literal["budget", "standard", "premium"]

ExpenseCategory = Literal[
    "food",
    "accommodation",
    "places",
    "transportation",
]


class TripCreate(BaseModel):
    """Schema for creating a new trip."""

    destination_id: int = Field(gt=0)
    start_date: date
    end_date: date
    travellers: int = Field(default=1, ge=1)
    budget: Decimal = Field(ge=0, max_digits=12, decimal_places=2)

    travel_style: TravelStyle = "standard"

    expense_categories: list[ExpenseCategory] = Field(
        default_factory=lambda: [
            "food",
            "accommodation",
            "places",
            "transportation",
        ],
        min_length=1,
    )

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError("End date cannot be before start date.")
        return self


class TripUpdate(BaseModel):
    """Schema for updating an existing trip."""

    destination_id: int | None = Field(default=None, gt=0)
    start_date: date | None = None
    end_date: date | None = None
    travellers: int | None = Field(default=None, ge=1)

    budget: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )

    travel_style: TravelStyle | None = None

    expense_categories: list[ExpenseCategory] | None = Field(
        default=None,
        min_length=1,
    )

    status: str | None = Field(default=None, min_length=1, max_length=30)

    model_config = ConfigDict(str_strip_whitespace=True)

    @model_validator(mode="after")
    def validate_dates(self):
        if (
            self.start_date is not None
            and self.end_date is not None
            and self.end_date < self.start_date
        ):
            raise ValueError("End date cannot be before start date.")
        return self


class TripResponse(BaseModel):
    """Schema for returning trip information."""

    id: int
    user_id: int
    destination_id: int
    start_date: date
    end_date: date
    travellers: int
    budget: Decimal
    travel_style: TravelStyle
    expense_categories: list[ExpenseCategory]
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_validator("expense_categories", mode="before")
    @classmethod
    def sanitize_expense_categories(cls, value):
        if isinstance(value, list):
            valid = {"food", "accommodation", "places", "transportation"}
            cleaned = [c for c in value if c in valid]
            return cleaned or ["food", "accommodation", "places", "transportation"]
        return value
