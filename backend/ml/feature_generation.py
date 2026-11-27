
from datetime import date, timedelta

import numpy as np
import pandas as pd

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models.aqi_observation import AQIObservation
from backend.models.destination import Destination


HISTORICAL_SOURCE = "city_day_genuine.csv"
AQI_SCALE = "INDIAN_AQI"


def generate_historical_features(
    db: Session,
    city: str,
    target_date: date,
) -> dict:
    """
    Generate the 20 model features for a city's next-day AQI prediction.

    Uses only genuine historical Indian-AQI observations.
    Missing dates remain missing and are never fabricated.
    """

    if not city or not city.strip():
        raise ValueError("City must be provided.")

    destination = db.scalar(
        select(Destination).where(
            Destination.city.ilike(city.strip()),
            Destination.country.ilike("India"),
        )
    )

    if destination is None:
        raise ValueError(
            f"No destination found for city: {city}"
        )

    observations = db.scalars(
        select(AQIObservation)
        .where(
            AQIObservation.destination_id == destination.id,
            AQIObservation.aqi_scale == AQI_SCALE,
            AQIObservation.source == HISTORICAL_SOURCE,
            AQIObservation.aqi_value.is_not(None),
        )
        .order_by(AQIObservation.observed_at.asc())
    ).all()

    if not observations:
        raise ValueError(
            f"No historical Indian AQI data available for {city}."
        )

    dates = [
        observation.observed_at.date()
        for observation in observations
    ]

    values = [
        float(observation.aqi_value)
        for observation in observations
    ]

    history = pd.Series(
        values,
        index=pd.to_datetime(dates),
        dtype="float64",
    )

    history = history[~history.index.duplicated(keep="last")]
    history = history.sort_index()

    latest_date = history.index.max().date()

    if target_date != latest_date + timedelta(days=1):
        raise ValueError(
            f"Next-day prediction requires the latest observation "
            f"to be from {target_date - timedelta(days=1)}. "
            f"Latest available observation for {city} is "
            f"{latest_date}."
        )

    # Match the training pipeline: create a complete daily calendar.
    calendar = pd.date_range(
        start=history.index.min(),
        end=pd.Timestamp(target_date),
        freq="D",
    )

    series = history.reindex(calendar)

    # The target date has no actual AQI observation yet.
    previous = series.shift(1)

    target = pd.Timestamp(target_date)

    features = {
        "City": destination.city,

        "aqi_lag_1": series.shift(1).loc[target],
        "aqi_lag_2": series.shift(2).loc[target],
        "aqi_lag_3": series.shift(3).loc[target],
        "aqi_lag_7": series.shift(7).loc[target],
        "aqi_lag_14": series.shift(14).loc[target],
        "aqi_lag_30": series.shift(30).loc[target],

        "aqi_rolling_mean_3": (
            previous.rolling(3, min_periods=1).mean().loc[target]
        ),
        "aqi_rolling_mean_7": (
            previous.rolling(7, min_periods=1).mean().loc[target]
        ),
        "aqi_rolling_mean_14": (
            previous.rolling(14, min_periods=1).mean().loc[target]
        ),
        "aqi_rolling_mean_30": (
            previous.rolling(30, min_periods=1).mean().loc[target]
        ),

        "history_count_7": (
            previous.rolling(7, min_periods=1).count().loc[target]
        ),
        "history_count_30": (
            previous.rolling(30, min_periods=1).count().loc[target]
        ),

        "month": target.month,
        "day_of_week": target.dayofweek,
        "day_of_year": target.dayofyear,

        "month_sin": np.sin(2 * np.pi * target.month / 12),
        "month_cos": np.cos(2 * np.pi * target.month / 12),

        "day_of_year_sin": np.sin(
            2 * np.pi * target.dayofyear / 365.25
        ),
        "day_of_year_cos": np.cos(
            2 * np.pi * target.dayofyear / 365.25
        ),
    }

    return {
        key: (
            float(value)
            if isinstance(value, (np.floating, np.integer))
            else value
        )
        for key, value in features.items()
    }
