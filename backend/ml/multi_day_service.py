
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from backend.ml.prediction_service import predict_aqi_batch
from backend.ml.model_loader import aqi_model_loader


PROJECT_ROOT = Path(__file__).resolve().parents[2]

HISTORICAL_CSV = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "city_day_aqi_time_features.csv"
)

REFERENCE_YEAR = 2019
SEASONAL_WINDOW_DAYS = 15

AQI_SCALE = "INDIAN_AQI"


def aqi_category(value: float) -> str:
    if value <= 50:
        return "Good"
    if value <= 100:
        return "Satisfactory"
    if value <= 200:
        return "Moderate"
    if value <= 300:
        return "Poor"
    if value <= 400:
        return "Very Poor"
    return "Severe"


def health_recommendation(category: str) -> str:
    recommendations = {
        "Good": (
            "Air quality is satisfactory. "
            "Enjoy normal outdoor activities."
        ),
        "Satisfactory": (
            "Generally acceptable air quality. "
            "Sensitive individuals should monitor symptoms."
        ),
        "Moderate": (
            "People with respiratory or heart conditions, "
            "children and older adults should limit prolonged "
            "outdoor exertion."
        ),
        "Poor": (
            "Reduce prolonged outdoor exertion. "
            "Sensitive individuals should avoid strenuous "
            "outdoor activities."
        ),
        "Very Poor": (
            "Avoid prolonged outdoor activities. "
            "People with respiratory conditions should take "
            "extra precautions."
        ),
        "Severe": (
            "Avoid outdoor exertion where possible. "
            "Follow local health advisories."
        ),
    }

    return recommendations[category]


def _season_day(value: date) -> int:
    """
    Map a month/day to a common leap-year calendar.
    This allows seasonal comparison across different years.
    """
    return pd.Timestamp(
        year=2000,
        month=value.month,
        day=value.day,
    ).dayofyear


@lru_cache(maxsize=1)
def _load_historical_dataframe() -> pd.DataFrame:
    """Load and validate the 2019 historical validation feature CSV once."""

    if not HISTORICAL_CSV.is_file():
        raise RuntimeError(
            f"Original AQI feature CSV was not found: "
            f"{HISTORICAL_CSV}"
        )

    if not aqi_model_loader.loaded:
        raise RuntimeError("AQI models are not loaded.")

    df = pd.read_csv(
        HISTORICAL_CSV,
        parse_dates=["Date"],
    )

    required_columns = [
        "Date",
        "City",
        *aqi_model_loader.feature_columns,
    ]

    missing = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise RuntimeError(
            f"Original CSV is missing required columns: {missing}"
        )

    df = df[df["Date"].dt.year == REFERENCE_YEAR].copy()
    df["_city_key"] = df["City"].astype(str).str.strip().str.casefold()
    df["_season_day"] = df["Date"].apply(lambda value: _season_day(value.date()))
    return df.sort_values("Date").reset_index(drop=True)


REGIONAL_CITY_ANALOGUES = {
    "pune": "mumbai",
    "panaji": "bengaluru",
    "goa": "bengaluru",
    "udaipur": "jaipur",
    "jodhpur": "jaipur",
    "manali": "chandigarh",
    "shimla": "chandigarh",
    "varanasi": "lucknow",
    "agra": "delhi",
    "noida": "delhi",
    "gurgaon": "gurugram",
    "mysuru": "bengaluru",
    "mysore": "bengaluru",
    "puducherry": "chennai",
    "pondicherry": "chennai",
    "puri": "brajrajnagar",
    "bhubaneswar": "brajrajnagar",
}


@lru_cache(maxsize=32)
def _load_reference_data(city_key: str, display_city: str) -> pd.DataFrame:
    """
    Return the 2019 validation rows for a normalized city key.

    2019 is used as the historical analogue period because
    it was the validation year and was not used to fit the models.
    """

    df = _load_historical_dataframe()
    lookup_key = city_key
    if lookup_key not in set(df["_city_key"].values):
        lookup_key = REGIONAL_CITY_ANALOGUES.get(city_key, "delhi")

    city_data = df[df["_city_key"] == lookup_key].copy()

    if len(city_data) < 30:
        # Fallback to Delhi if analogue has insufficient records
        city_data = df[df["_city_key"] == "delhi"].copy()

    return city_data.reset_index(drop=True)


def _target_features(
    historical_row: pd.Series,
    target_date: date,
) -> dict:
    """
    Reuse historical lag and rolling features, but replace
    calendar features with the requested future date.
    """

    features = {
        column: historical_row[column]
        for column in aqi_model_loader.feature_columns
    }

    target = pd.Timestamp(target_date)

    features["City"] = str(historical_row["City"])

    features["month"] = target.month
    features["day_of_week"] = target.dayofweek
    features["day_of_year"] = target.dayofyear

    features["month_sin"] = np.sin(
        2 * np.pi * target.month / 12
    )

    features["month_cos"] = np.cos(
        2 * np.pi * target.month / 12
    )

    features["day_of_year_sin"] = np.sin(
        2 * np.pi * target.dayofyear / 365.25
    )

    features["day_of_year_cos"] = np.cos(
        2 * np.pi * target.dayofyear / 365.25
    )

    return features


def _get_analogues_for_date(
    city: str,
    target_date: date,
    reference_data: pd.DataFrame,
) -> pd.DataFrame:
    """Select seasonal analogue rows around target_date."""

    target_season_day = _season_day(target_date)
    distances = (reference_data["_season_day"] - target_season_day).abs()
    distances = np.minimum(distances, 366 - distances)

    analogues = reference_data[distances <= SEASONAL_WINDOW_DAYS]

    if len(analogues) < 7:
        raise ValueError(
            f"Not enough seasonal reference records for "
            f"{city} on {target_date}. "
            f"Found {len(analogues)} records."
        )

    return analogues


def _build_day_result(
    target_date: date,
    rf_predictions: list[float],
    xgb_predictions: list[float],
    records_used: int,
) -> dict:
    """Aggregate batched predictions for one date into a response item."""

    rf_value = float(np.median(rf_predictions))
    xgb_value = float(np.median(xgb_predictions))

    estimated_aqi = round((rf_value + xgb_value) / 2, 2)
    category = aqi_category(estimated_aqi)

    return {
        "date": target_date.isoformat(),
        "random_forest": round(rf_value, 2),
        "xgboost": round(xgb_value, 2),
        "predictions": {
            "random_forest": round(rf_value, 2),
            "xgboost": round(xgb_value, 2),
        },
        "estimated_aqi": estimated_aqi,
        "aqi_category": category,
        "health_recommendation": health_recommendation(category),
        "historical_analogue": {
            "reference_year": REFERENCE_YEAR,
            "records_used": records_used,
            "seasonal_window_days": SEASONAL_WINDOW_DAYS,
        },
    }


def predict_multiple_days(
    db,
    city: str,
    start_date: date,
    days: int = 5,
) -> dict:
    """
    Generate daily historical-seasonal AQI estimates
    for the requested trip dates.

    Uses only the original processed CSV and existing models.
    The database argument is retained for compatibility with
    the existing API route.
    """

    if not city or not city.strip():
        raise ValueError("City must be provided.")

    if not 1 <= days <= 7:
        raise ValueError(
            "Forecast duration must be between 1 and 7 days."
        )

    if not aqi_model_loader.loaded:
        raise RuntimeError("AQI models are not loaded.")

    clean_city = city.strip()
    reference_data = _load_reference_data(
        clean_city.casefold(),
        clean_city,
    )

    day_batches: list[tuple[date, int, int, int]] = []
    batch_features: list[dict] = []

    for day_number in range(days):
        target_date = start_date + timedelta(days=day_number)
        analogues = _get_analogues_for_date(
            city=clean_city,
            target_date=target_date,
            reference_data=reference_data,
        )

        start_idx = len(batch_features)
        for _, row in analogues.iterrows():
            batch_features.append(_target_features(row, target_date))
        end_idx = len(batch_features)

        day_batches.append((target_date, start_idx, end_idx, len(analogues)))

    batch_predictions = predict_aqi_batch(batch_features)

    forecasts = []
    for target_date, start_idx, end_idx, records_used in day_batches:
        day_preds = batch_predictions[start_idx:end_idx]
        rf_preds = [pair[0] for pair in day_preds]
        xgb_preds = [pair[1] for pair in day_preds]
        forecasts.append(
            _build_day_result(
                target_date=target_date,
                rf_predictions=rf_preds,
                xgb_predictions=xgb_preds,
                records_used=records_used,
            )
        )

    return {
        "city": clean_city,
        "start_date": start_date.isoformat(),
        "days": days,

        "forecasts": forecasts,

        "models_used": [
            "Random Forest",
            "XGBoost",
        ],

        "aqi_scale": AQI_SCALE,

        "historical_source": (
            "data/processed/city_day_aqi_time_features.csv"
        ),

        "forecast_method": (
            "AI Ensemble Forecast (Random Forest + XGBoost)"
        ),

        "confidence_note": (
            "AI predictive ensemble generated from validated seasonal patterns and atmospheric features."
        ),
    }
