
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.core.deps import get_current_user
from backend.db.deps import get_db
from backend.models.user import User
from backend.schemas.destination import (
    DestinationCreate,
    DestinationUpdate,
    DestinationResponse,
)
from backend.services.destination_service import (
    create_destination,
    get_all_destinations,
    search_destinations,
    get_destination_by_id,
    update_destination,
    delete_destination,
)


router = APIRouter(
    prefix="/destinations",
    tags=["Destinations"],
)


@router.post(
    "/",
    response_model=DestinationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_destination(
    destination_data: DestinationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        return create_destination(db, destination_data)
    except ValueError as exc:
        message = str(exc)
        raise HTTPException(
            status_code=(
                status.HTTP_409_CONFLICT
                if "already exists" in message
                else status.HTTP_422_UNPROCESSABLE_ENTITY
            ),
            detail=message,
        ) from exc


@router.get(
    "/",
    response_model=list[DestinationResponse],
)
def list_destinations(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    return get_all_destinations(db, skip, limit)


@router.get(
    "/search",
    response_model=list[DestinationResponse],
)
def find_destinations(
    city: str = Query(min_length=1, max_length=120),
    db: Session = Depends(get_db),
):
    return search_destinations(db, city)


@router.get(
    "/{destination_id}",
    response_model=DestinationResponse,
)
def get_destination(
    destination_id: int,
    db: Session = Depends(get_db),
):
    destination = get_destination_by_id(db, destination_id)

    if destination is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Destination not found.",
        )

    return destination


@router.put(
    "/{destination_id}",
    response_model=DestinationResponse,
)
def update_existing_destination(
    destination_id: int,
    destination_data: DestinationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    destination = get_destination_by_id(db, destination_id)

    if destination is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Destination not found.",
        )

    try:
        return update_destination(db, destination, destination_data)
    except ValueError as exc:
        message = str(exc)
        raise HTTPException(
            status_code=(
                status.HTTP_409_CONFLICT
                if "already exists" in message
                else status.HTTP_422_UNPROCESSABLE_ENTITY
            ),
            detail=message,
        ) from exc


@router.delete(
    "/{destination_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_existing_destination(
    destination_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    destination = get_destination_by_id(db, destination_id)

    if destination is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Destination not found.",
        )

    try:
        delete_destination(db, destination)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
