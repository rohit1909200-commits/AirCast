
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.db.deps import get_db
from backend.schemas.aqi import (
    AQIObservationResponse,
    AQIForecastResponse,
)
from backend.services.aqi_service import (
    get_destination_for_aqi,
    fetch_and_save_current_aqi,
    fetch_and_save_aqi_forecast,
)


router = APIRouter(
    prefix="/aqi",
    tags=["Air Quality"],
)


@router.get(
    "/{destination_id}/current",
    response_model=AQIObservationResponse,
)
def get_current_aqi(
    destination_id: int,
    db: Session = Depends(get_db),
):
    """Fetch and return the latest AQI observation."""

    destination = get_destination_for_aqi(
        db,
        destination_id,
    )

    if destination is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Destination not found.",
        )

    try:
        return fetch_and_save_current_aqi(
            db,
            destination,
        )

    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc


@router.get(
    "/{destination_id}/forecast",
    response_model=list[AQIForecastResponse],
)
def get_aqi_forecast(
    destination_id: int,
    db: Session = Depends(get_db),
):
    """Fetch and return the seven-day hourly AQI forecast."""

    destination = get_destination_for_aqi(
        db,
        destination_id,
    )

    if destination is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Destination not found.",
        )

    try:
        return fetch_and_save_aqi_forecast(
            db,
            destination,
        )

    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
