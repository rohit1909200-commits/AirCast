import json
from pathlib import Path
from typing import Any

import joblib


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_DIRECTORY = PROJECT_ROOT / "models" / "aqi_regression"

FEATURE_COLUMNS_PATH = MODEL_DIRECTORY / "feature_columns.json"

RANDOM_FOREST_PATH = (
    MODEL_DIRECTORY / "random_forest_regressor.pkl"
)

XGBOOST_PATH = (
    MODEL_DIRECTORY / "xgboost_regressor.pkl"
)


class AQIModelLoader:
    """Load and manage the trained AirCast AQI regression models."""

    def __init__(self) -> None:
        self.feature_columns: list[str] = []
        self.random_forest: Any = None
        self.xgboost: Any = None
        self.loaded: bool = False

    def load_models(self) -> None:
        """Load feature definitions and both trained models."""

        required_files = [
            FEATURE_COLUMNS_PATH,
            RANDOM_FOREST_PATH,
            XGBOOST_PATH,
        ]

        missing_files = [
            str(path)
            for path in required_files
            if not path.is_file()
        ]

        if missing_files:
            raise FileNotFoundError(
                "Required AQI model files are missing: "
                + ", ".join(missing_files)
            )

        with FEATURE_COLUMNS_PATH.open(
            "r",
            encoding="utf-8",
        ) as file:
            self.feature_columns = json.load(file)

        if not isinstance(self.feature_columns, list):
            raise ValueError(
                "feature_columns.json must contain a JSON list."
            )

        if len(self.feature_columns) != 20:
            raise ValueError(
                "Expected 20 model features, but found "
                f"{len(self.feature_columns)}."
            )

        if len(set(self.feature_columns)) != len(
            self.feature_columns
        ):
            raise ValueError(
                "Duplicate feature names found."
            )

        self.random_forest = joblib.load(
            RANDOM_FOREST_PATH
        )

        self.xgboost = joblib.load(
            XGBOOST_PATH
        )

        self.loaded = True

    def get_status(self) -> dict:
        """Return the current model-loading status."""

        return {
            "loaded": self.loaded,
            "feature_count": len(self.feature_columns),
            "models": {
                "random_forest": self.random_forest is not None,
                "xgboost": self.xgboost is not None,
            },
        }


aqi_model_loader = AQIModelLoader()
