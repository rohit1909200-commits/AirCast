from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class AQIObservationResponse(BaseModel):
    """Response schema for current air-quality observations."""

    id: int
    destination_id: int
    observed_at: datetime
    aqi_value: int | None
    pm25: Decimal | None
    pm10: Decimal | None
    no2: Decimal | None
    so2: Decimal | None
    co: Decimal | None
    o3: Decimal | None
    aqi_scale: str | None
    source: str

    model_config = ConfigDict(from_attributes=True)


class AQIForecastResponse(BaseModel):
    """Response schema for hourly air-quality forecasts."""

    id: int
    destination_id: int
    generated_at: datetime
    forecast_for: datetime
    aqi_value: Decimal | None
    aqi_scale: str | None
    source: str
    model_name: str | None
    model_version: str | None
    forecast_horizon_days: int | None
    confidence_note: str | None

    model_config = ConfigDict(from_attributes=True)
