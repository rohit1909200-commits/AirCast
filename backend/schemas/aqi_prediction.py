
from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class AQIPredictionRequest(BaseModel):
    """Input schema for the trained AQI regression models."""

    City: str = Field(min_length=1, max_length=120)

    aqi_lag_1: float | None = None
    aqi_lag_2: float | None = None
    aqi_lag_3: float | None = None
    aqi_lag_7: float | None = None
    aqi_lag_14: float | None = None
    aqi_lag_30: float | None = None

    aqi_rolling_mean_3: float | None = None
    aqi_rolling_mean_7: float | None = None
    aqi_rolling_mean_14: float | None = None
    aqi_rolling_mean_30: float | None = None

    history_count_7: float | None = None
    history_count_30: float | None = None

    month: float
    day_of_week: float
    day_of_year: float

    month_sin: float
    month_cos: float
    day_of_year_sin: float
    day_of_year_cos: float

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )


class AutomaticAQIPredictionRequest(BaseModel):
    """Request schema for automatic historical feature generation."""

    city: str = Field(min_length=1, max_length=120)
    target_date: date

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )


class MultiDayAQIPredictionRequest(BaseModel):
    """Request schema for recursive multi-day AQI prediction."""

    city: str = Field(min_length=1, max_length=120)
    start_date: date
    days: int = Field(default=5, ge=1, le=7)

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
    )
