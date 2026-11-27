from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.core.deps import get_current_user
from backend.db.deps import get_db
from backend.models.user import User
from backend.schemas.itinerary import (
    ItineraryDayCreate,
    ItineraryDayUpdate,
    ItineraryDayResponse,
    ItineraryItemCreate,
    ItineraryItemUpdate,
    ItineraryItemResponse,
)
from backend.services.itinerary_service import (
    create_itinerary_day,
    get_trip_itinerary_days,
    get_itinerary_day_by_id,
    update_itinerary_day,
    delete_itinerary_day,
    create_itinerary_item,
    get_day_itinerary_items,
    get_itinerary_item_by_id,
    update_itinerary_item,
    delete_itinerary_item,
)


router = APIRouter(
    prefix="/itinerary",
    tags=["Itinerary"],
)


# ============================================================
# ITINERARY DAY ENDPOINTS
# ============================================================

@router.post(
    "/days",
    response_model=ItineraryDayResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_itinerary_day(
    day_data: ItineraryDayCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a day in a trip owned by the authenticated user."""

    try:
        return create_itinerary_day(
            db,
            current_user.id,
            day_data,
        )

    except ValueError as exc:
        message = str(exc)

        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
                if message in ("Trip not found.",)
                else status.HTTP_409_CONFLICT
                if "already exists" in message
                else status.HTTP_422_UNPROCESSABLE_ENTITY
            ),
            detail=message,
        ) from exc


@router.get(
    "/trips/{trip_id}/days",
    response_model=list[ItineraryDayResponse],
)
def list_itinerary_days(
    trip_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all itinerary days for an owned trip."""

    try:
        return get_trip_itinerary_days(
            db,
            trip_id,
            current_user.id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.get(
    "/days/{day_id}",
    response_model=ItineraryDayResponse,
)
def get_itinerary_day(
    day_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get one itinerary day belonging to the authenticated user."""

    day = get_itinerary_day_by_id(
        db,
        day_id,
        current_user.id,
    )

    if day is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary day not found.",
        )

    return day


@router.put(
    "/days/{day_id}",
    response_model=ItineraryDayResponse,
)
def edit_itinerary_day(
    day_id: int,
    day_data: ItineraryDayUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an itinerary day belonging to the authenticated user."""

    day = get_itinerary_day_by_id(
        db,
        day_id,
        current_user.id,
    )

    if day is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary day not found.",
        )

    try:
        return update_itinerary_day(
            db,
            day,
            current_user.id,
            day_data,
        )

    except ValueError as exc:
        message = str(exc)

        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
                if message == "Trip not found."
                else status.HTTP_409_CONFLICT
                if "already exists" in message
                else status.HTTP_422_UNPROCESSABLE_ENTITY
            ),
            detail=message,
        ) from exc


@router.delete(
    "/days/{day_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_itinerary_day(
    day_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an itinerary day and its associated activities."""

    day = get_itinerary_day_by_id(
        db,
        day_id,
        current_user.id,
    )

    if day is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary day not found.",
        )

    delete_itinerary_day(db, day)

    return None


# ============================================================
# ITINERARY ITEM ENDPOINTS
# ============================================================

@router.post(
    "/items",
    response_model=ItineraryItemResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_itinerary_item(
    item_data: ItineraryItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create an activity in an owned itinerary day."""

    try:
        return create_itinerary_item(
            db,
            current_user.id,
            item_data,
        )

    except ValueError as exc:
        message = str(exc)

        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
                if message in (
                    "Itinerary day not found.",
                    "Trip not found.",
                    "Place not found or inactive.",
                )
                else status.HTTP_409_CONFLICT
                if "already exists" in message
                else status.HTTP_422_UNPROCESSABLE_ENTITY
            ),
            detail=message,
        ) from exc


@router.get(
    "/days/{day_id}/items",
    response_model=list[ItineraryItemResponse],
)
def list_itinerary_items(
    day_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List activities for an owned itinerary day."""

    try:
        return get_day_itinerary_items(
            db,
            day_id,
            current_user.id,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.get(
    "/items/{item_id}",
    response_model=ItineraryItemResponse,
)
def get_itinerary_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get one activity belonging to the authenticated user."""

    item = get_itinerary_item_by_id(
        db,
        item_id,
        current_user.id,
    )

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary item not found.",
        )

    return item


@router.put(
    "/items/{item_id}",
    response_model=ItineraryItemResponse,
)
def edit_itinerary_item(
    item_id: int,
    item_data: ItineraryItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an activity belonging to the authenticated user."""

    item = get_itinerary_item_by_id(
        db,
        item_id,
        current_user.id,
    )

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary item not found.",
        )

    try:
        return update_itinerary_item(
            db,
            item,
            current_user.id,
            item_data,
        )

    except ValueError as exc:
        message = str(exc)

        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
                if message in (
                    "Itinerary day not found.",
                    "Trip not found.",
                    "Place not found or inactive.",
                )
                else status.HTTP_409_CONFLICT
                if "already exists" in message
                else status.HTTP_422_UNPROCESSABLE_ENTITY
            ),
            detail=message,
        ) from exc


@router.delete(
    "/items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_itinerary_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an activity belonging to the authenticated user."""

    item = get_itinerary_item_by_id(
        db,
        item_id,
        current_user.id,
    )

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Itinerary item not found.",
        )

    delete_itinerary_item(db, item)

    return None
