from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.core.deps import get_current_user
from backend.db.deps import get_db
from backend.models.user import User
from backend.schemas.place import (
    PlaceCreate,
    PlaceUpdate,
    PlaceResponse,
)
from backend.services.place_service import (
    create_place,
    get_places,
    search_places,
    get_place_by_id,
    update_place,
    delete_place,
)


router = APIRouter(
    prefix="/places",
    tags=["Places"],
)


@router.post(
    "/",
    response_model=PlaceResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_place(
    place_data: PlaceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a new place."""

    try:
        return create_place(db, place_data)

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND
            if str(exc) == "Destination not found."
            else status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.get(
    "/",
    response_model=list[PlaceResponse],
)
def list_places(
    destination_id: int | None = Query(default=None, gt=0),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """List active places, optionally filtered by destination."""

    return get_places(
        db,
        destination_id=destination_id,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/search",
    response_model=list[PlaceResponse],
)
def find_places(
    q: str = Query(min_length=1, max_length=100),
    destination_id: int | None = Query(default=None, gt=0),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Search active places by name, category, or description."""

    return search_places(
        db,
        query=q,
        destination_id=destination_id,
        skip=skip,
        limit=limit,
    )


@router.get(
    "/{place_id}",
    response_model=PlaceResponse,
)
def get_place(
    place_id: int,
    db: Session = Depends(get_db),
):
    """Get one active place."""

    place = get_place_by_id(db, place_id)

    if place is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Place not found.",
        )

    return place


@router.put(
    "/{place_id}",
    response_model=PlaceResponse,
)
def edit_place(
    place_id: int,
    place_data: PlaceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update an existing place."""

    place = get_place_by_id(db, place_id)

    if place is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Place not found.",
        )

    try:
        return update_place(db, place, place_data)

    except ValueError as exc:
        message = str(exc)

        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
                if message == "Destination not found."
                else status.HTTP_409_CONFLICT
                if message.startswith("A place with this name")
                else status.HTTP_422_UNPROCESSABLE_ENTITY
            ),
            detail=message,
        ) from exc


@router.delete(
    "/{place_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_place(
    place_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an existing place."""

    place = get_place_by_id(db, place_id)

    if place is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Place not found.",
        )

    delete_place(db, place)

    return None
