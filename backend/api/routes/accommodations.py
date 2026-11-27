from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.core.deps import get_current_user
from backend.db.deps import get_db
from backend.models.user import User
from backend.schemas.accommodation import (
    AccommodationCreate,
    AccommodationUpdate,
    AccommodationResponse,
)
from backend.services.accommodation_service import (
    create_accommodation,
    get_accommodations,
    search_accommodations,
    get_accommodation_by_id,
    update_accommodation,
    delete_accommodation,
)


router = APIRouter(
    prefix="/accommodations",
    tags=["Accommodations"],
)


@router.post(
    "/",
    response_model=AccommodationResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_accommodation(
    accommodation_data: AccommodationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a new accommodation."""

    try:
        return create_accommodation(db, accommodation_data)

    except ValueError as exc:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
                if str(exc) == "Destination not found."
                else status.HTTP_409_CONFLICT
            ),
            detail=str(exc),
        ) from exc


@router.get(
    "/",
    response_model=list[AccommodationResponse],
)
def list_accommodations(
    destination_id: int | None = Query(default=None, gt=0),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """List active accommodations, optionally by destination."""

    return get_accommodations(
        db,
        destination_id=destination_id,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/search",
    response_model=list[AccommodationResponse],
)
def find_accommodations(
    q: str = Query(min_length=1, max_length=100),
    destination_id: int | None = Query(default=None, gt=0),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Search accommodations by name, type, or description."""

    return search_accommodations(
        db,
        query=q,
        destination_id=destination_id,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/{accommodation_id}",
    response_model=AccommodationResponse,
)
def get_accommodation(
    accommodation_id: int,
    db: Session = Depends(get_db),
):
    """Get one active accommodation."""

    accommodation = get_accommodation_by_id(
        db,
        accommodation_id,
    )

    if accommodation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Accommodation not found.",
        )

    return accommodation


@router.put(
    "/{accommodation_id}",
    response_model=AccommodationResponse,
)
def edit_accommodation(
    accommodation_id: int,
    accommodation_data: AccommodationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an existing accommodation."""

    accommodation = get_accommodation_by_id(
        db,
        accommodation_id,
    )

    if accommodation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Accommodation not found.",
        )

    try:
        return update_accommodation(
            db,
            accommodation,
            accommodation_data,
        )

    except ValueError as exc:
        message = str(exc)

        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
                if message == "Destination not found."
                else status.HTTP_409_CONFLICT
                if message.startswith("An accommodation with this name")
                else status.HTTP_422_UNPROCESSABLE_ENTITY
            ),
            detail=message,
        ) from exc


@router.delete(
    "/{accommodation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_accommodation(
    accommodation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an existing accommodation."""

    accommodation = get_accommodation_by_id(
        db,
        accommodation_id,
    )

    if accommodation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Accommodation not found.",
        )

    delete_accommodation(db, accommodation)

    return None
