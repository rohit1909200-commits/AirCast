
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.deps import get_current_user_optional
from backend.db.deps import get_db
from backend.models.user import User
from backend.schemas.aqi_prediction import (
    AQIPredictionRequest,
    AutomaticAQIPredictionRequest,
    MultiDayAQIPredictionRequest,
)
from backend.ml.prediction_service import predict_aqi
from backend.ml.feature_generation import generate_historical_features
from backend.ml.multi_day_service import predict_multiple_days


router = APIRouter(
    prefix="/ml",
    tags=["ML Predictions"],
)


@router.post("/predict")
def generate_aqi_prediction(
    prediction_data: AQIPredictionRequest,
    current_user: User | None = Depends(get_current_user_optional),
):
    """Generate AQI predictions using manually supplied features."""

    try:
        return predict_aqi(prediction_data.model_dump())

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.post("/predict/automatic")
def generate_automatic_aqi_prediction(
    prediction_data: AutomaticAQIPredictionRequest,
    current_user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    """Generate features automatically from historical database data."""

    try:
        features = generate_historical_features(
            db=db,
            city=prediction_data.city,
            target_date=prediction_data.target_date,
        )

        prediction = predict_aqi(features)

        return {
            **prediction,
            "prediction_date": prediction_data.target_date,
            "feature_generation": "automatic",
            "historical_source": "city_day_genuine.csv",
            "aqi_scale": "INDIAN_AQI",
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.post("/predict/multi-day")
def generate_multi_day_aqi_prediction(
    prediction_data: MultiDayAQIPredictionRequest,
    current_user: User | None = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
):
    """Generate recursive multi-day AQI predictions."""

    try:
        return predict_multiple_days(
            db=db,
            city=prediction_data.city,
            start_date=prediction_data.start_date,
            days=prediction_data.days,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
