
from datetime import datetime, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

import requests
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models.aqi_observation import AQIObservation
from backend.models.aqi_forecast import AQIForecast
from backend.models.destination import Destination


OPEN_METEO_AQI_URL = (
    "https://air-quality-api.open-meteo.com/v1/air-quality"
)

AQI_VARIABLES = [
    "us_aqi",
    "pm2_5",
    "pm10",
    "carbon_monoxide",
    "nitrogen_dioxide",
    "sulphur_dioxide",
    "ozone",
]

AQI_SOURCE = "Open-Meteo"
AQI_SCALE = "US_AQI"



def fetch_open_meteo_air_quality(
    latitude: float | None,
    longitude: float | None,
) -> dict:
    """Fetch current and hourly air-quality data from Open-Meteo."""

    if latitude is None or longitude is None:
        raise RuntimeError(
            "Open-Meteo data is unavailable because this destination "
            "does not have geographic coordinates."
        )

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": ",".join(AQI_VARIABLES),
        "hourly": ",".join(AQI_VARIABLES),
        "forecast_days": 7,
        "timezone": "auto",
    }

    try:
        response = requests.get(
            OPEN_METEO_AQI_URL,
            params=params,
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()

    except requests.RequestException as exc:
        raise RuntimeError(
            f"Unable to fetch air-quality data from Open-Meteo: {exc}"
        ) from exc

    except ValueError as exc:
        raise RuntimeError(
            "Open-Meteo returned an invalid JSON response."
        ) from exc

    if data.get("error"):
        raise RuntimeError(
            f"Open-Meteo API error: {data.get('reason', 'Unknown error')}"
        )

    if not isinstance(data.get("current"), dict):
        raise RuntimeError(
            "Open-Meteo response does not contain current air-quality data."
        )

    if not isinstance(data.get("hourly"), dict):
        raise RuntimeError(
            "Open-Meteo response does not contain hourly air-quality data."
        )

    if not isinstance(data.get("timezone"), str):
        raise RuntimeError(
            "Open-Meteo response does not contain timezone information."
        )

    return data



def _to_decimal(value) -> Decimal | None:
    """Convert an API value to Decimal, preserving missing values."""

    if value is None:
        return None

    return Decimal(str(value))


def _parse_api_datetime(
    value: str | None,
    timezone_name: str,
) -> datetime:
    """Convert Open-Meteo local time to an aware UTC datetime."""

    if not value or not isinstance(value, str):
        raise RuntimeError(
            "Open-Meteo response is missing a valid timestamp."
        )

    try:
        local_time = datetime.fromisoformat(value)

        if local_time.tzinfo is None:
            local_time = local_time.replace(
                tzinfo=ZoneInfo(timezone_name)
            )
    except Exception as exc:
        raise RuntimeError(
            f"Open-Meteo returned an invalid timestamp or timezone: {exc}"
        ) from exc

    return local_time.astimezone(timezone.utc)


def get_destination_for_aqi(
    db: Session,
    destination_id: int,
) -> Destination | None:
    """Find a destination by ID."""

    return db.get(Destination, destination_id)


def save_current_observation(
    db: Session,
    destination_id: int,
    current_data: dict,
    timezone_name: str,
) -> AQIObservation:
    """Save or update the current AQI observation."""

    observed_at = _parse_api_datetime(
        current_data.get("time"),
        timezone_name,
    )

    statement = select(AQIObservation).where(
        AQIObservation.destination_id == destination_id,
        AQIObservation.observed_at == observed_at,
        AQIObservation.source == AQI_SOURCE,
    )

    observation = db.scalar(statement)

    if observation is None:
        observation = AQIObservation(
            destination_id=destination_id,
            observed_at=observed_at,
            source=AQI_SOURCE,
        )
        db.add(observation)

    aqi_value = current_data.get("us_aqi")

    observation.aqi_value = (
        int(round(float(aqi_value))) if aqi_value is not None else None
    )
    observation.aqi_scale = AQI_SCALE

    observation.pm25 = _to_decimal(current_data.get("pm2_5"))
    observation.pm10 = _to_decimal(current_data.get("pm10"))
    observation.no2 = _to_decimal(
        current_data.get("nitrogen_dioxide")
    )
    observation.so2 = _to_decimal(
        current_data.get("sulphur_dioxide")
    )
    observation.co = _to_decimal(
        current_data.get("carbon_monoxide")
    )
    observation.o3 = _to_decimal(current_data.get("ozone"))

    try:
        db.commit()
        db.refresh(observation)

    except Exception:
        db.rollback()
        raise

    return observation


def save_hourly_forecasts(
    db: Session,
    destination_id: int,
    hourly_data: dict,
    generated_at: datetime,
    timezone_name: str,
) -> list[AQIForecast]:
    """Save hourly AQI forecast records in bulk."""

    times = hourly_data.get("time")
    aqi_values = hourly_data.get("us_aqi")

    if not isinstance(times, list) or not isinstance(aqi_values, list):
        raise RuntimeError(
            "Open-Meteo response is missing hourly time or AQI arrays."
        )

    if len(times) != len(aqi_values):
        raise RuntimeError(
            "Hourly time and AQI arrays have different lengths."
        )

    forecasts_by_time: dict[datetime, AQIForecast] = {}

    for forecast_time, aqi_value in zip(times, aqi_values):
        forecast_for = _parse_api_datetime(
            forecast_time,
            timezone_name,
        )

        forecast = forecasts_by_time.get(forecast_for)
        if forecast is None:
            forecast = AQIForecast(
                destination_id=destination_id,
                forecast_for=forecast_for,
                generated_at=generated_at,
                source=AQI_SOURCE,
                aqi_scale=AQI_SCALE,
                model_name="Open-Meteo",
                model_version=None,
                forecast_horizon_days=7,
                confidence_note=(
                    "External forecast from Open-Meteo. "
                    "AQI scale: US AQI; not Indian CPCB AQI."
                ),
            )
            forecasts_by_time[forecast_for] = forecast

        forecast.aqi_value = _to_decimal(aqi_value)

    forecasts = list(forecasts_by_time.values())

    if not forecasts:
        return []

    try:
        db.add_all(forecasts)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return forecasts


def fetch_and_save_current_aqi(
    db: Session,
    destination: Destination,
) -> AQIObservation:
    """Fetch and store current AQI for a destination."""

    data = fetch_open_meteo_air_quality(
        destination.latitude,
        destination.longitude,
    )

    return save_current_observation(
        db,
        destination.id,
        data["current"],
        data["timezone"],
    )


def fetch_and_save_aqi_forecast(
    db: Session,
    destination: Destination,
) -> list[AQIForecast]:
    """Fetch and store the hourly AQI forecast."""

    data = fetch_open_meteo_air_quality(
        destination.latitude,
        destination.longitude,
    )

    generated_at = datetime.now(timezone.utc)

    return save_hourly_forecasts(
        db,
        destination.id,
        data["hourly"],
        generated_at,
        data["timezone"],
    )
