from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class TripExpenseCreate(BaseModel):
    trip_id: int = Field(gt=0)
    category: str = Field(min_length=2, max_length=80)
    description: str | None = None
    estimated_amount: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    actual_amount: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )
    currency: str = Field(default="INR", min_length=3, max_length=10)
    expense_date: datetime | None = None

    model_config = ConfigDict(str_strip_whitespace=True)


class TripExpenseUpdate(BaseModel):
    category: str | None = Field(default=None, min_length=2, max_length=80)
    description: str | None = None
    estimated_amount: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )
    actual_amount: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )
    currency: str | None = Field(default=None, min_length=3, max_length=10)
    expense_date: datetime | None = None

    model_config = ConfigDict(str_strip_whitespace=True)

    @model_validator(mode="after")
    def validate_not_all_fields_null(self):
        for field_name in self.model_fields_set:
            if getattr(self, field_name) is None and field_name != "description":
                raise ValueError(f"{field_name} cannot be null")
        return self


class TripExpenseResponse(BaseModel):
    id: int
    trip_id: int
    category: str
    description: str | None
    estimated_amount: Decimal
    actual_amount: Decimal | None
    currency: str
    expense_date: datetime | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TripExpenseSummary(BaseModel):
    trip_id: int
    currency: str
    total_estimated: Decimal
    total_actual: Decimal
    remaining_budget: Decimal
    total_expenses: int
