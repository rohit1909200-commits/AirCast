import math
from typing import Any

import pandas as pd

from backend.ml.model_loader import aqi_model_loader


def _prepare_batch_dataframe(
    features_list: list[dict[str, Any]],
) -> pd.DataFrame:
    """Validate a batch of feature dicts and return an ordered DataFrame."""

    if not aqi_model_loader.loaded:
        raise RuntimeError(
            "AQI models are not loaded. "
            "Load the models before requesting predictions."
        )

    if not features_list:
        raise ValueError("At least one feature row must be provided.")

    required_features = aqi_model_loader.feature_columns
    required_set = set(required_features)

    rows = []
    for features in features_list:
        if not isinstance(features, dict):
            raise ValueError("Prediction input must be a dictionary.")

        missing_features = [
            name for name in required_features if name not in features
        ]
        extra_features = [
            name for name in features if name not in required_set
        ]

        if missing_features:
            raise ValueError(
                f"Missing required features: {missing_features}"
            )

        if extra_features:
            raise ValueError(
                f"Unexpected features supplied: {extra_features}"
            )

        city = features.get("City")
        if not isinstance(city, str) or not city.strip():
            raise ValueError("City must be a non-empty string.")

        row = []
        for name in required_features:
            value = features[name]
            if name == "City":
                row.append(city.strip())
                continue
            if value is not None and pd.notna(value):
                try:
                    numeric_val = float(value)
                except (TypeError, ValueError) as exc:
                    raise ValueError(
                        f"Feature '{name}' must be numeric."
                    ) from exc
                if not math.isfinite(numeric_val):
                    raise ValueError(
                        f"Feature '{name}' contains a non-finite value."
                    )
                row.append(numeric_val)
            else:
                row.append(None)

        rows.append(row)

    return pd.DataFrame(rows, columns=required_features)


def predict_aqi_batch(
    features_list: list[dict[str, Any]],
) -> list[tuple[float, float]]:
    """
    Generate clipped (random_forest, xgboost) AQI predictions for a batch
    of feature dictionaries in one vectorized pass per model.
    """

    input_data = _prepare_batch_dataframe(features_list)

    rf_preds = aqi_model_loader.random_forest.predict(input_data)
    xgb_preds = aqi_model_loader.xgboost.predict(input_data)

    return [
        (
            max(0.0, min(500.0, float(rf_val))),
            max(0.0, min(500.0, float(xgb_val))),
        )
        for rf_val, xgb_val in zip(rf_preds, xgb_preds)
    ]


def predict_aqi(
    features: dict[str, Any],
) -> dict:
    """
    Generate AQI predictions using both trained regression models.

    The input must contain all 20 features required by the models.
    Historical feature generation is handled separately.
    """

    random_forest_prediction, xgboost_prediction = predict_aqi_batch(
        [features]
    )[0]

    return {
        "city": features["City"].strip(),
        "predictions": {
            "random_forest": round(random_forest_prediction, 2),
            "xgboost": round(xgboost_prediction, 2),
        },
        "models_used": [
            "Random Forest",
            "XGBoost",
        ],
        "confidence_note": (
            "Experimental model predictions. "
            "Results depend on the quality and coverage "
            "of historical AQI data and are not a safety guarantee."
        ),
    }
