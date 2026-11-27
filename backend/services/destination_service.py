
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models.destination import Destination
from backend.schemas.destination import (
    DestinationCreate,
    DestinationUpdate,
)


def create_destination(
    db: Session,
    destination_data: DestinationCreate,
) -> Destination:
    """Create a new destination."""

    city = destination_data.city.strip()
    state = (
        destination_data.state.strip()
        if destination_data.state
        else None
    )
    country = destination_data.country.strip()

    statement = select(Destination).where(
        func.lower(Destination.city) == city.lower(),
        func.lower(Destination.country) == country.lower(),
        func.lower(Destination.state) == state.lower()
        if state
        else Destination.state.is_(None),
    )

    existing = db.scalar(statement)

    if existing is not None:
        raise ValueError("This destination already exists.")

    destination = Destination(
        city=city,
        state=state,
        country=country,
        latitude=destination_data.latitude,
        longitude=destination_data.longitude,
    )

    try:
        db.add(destination)
        db.commit()
        db.refresh(destination)
    except Exception:
        db.rollback()
        raise

    return destination


def get_all_destinations(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> list[Destination]:
    """Return destinations with pagination."""

    statement = (
        select(Destination)
        .order_by(Destination.city.asc())
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def search_destinations(
    db: Session,
    city: str,
) -> list[Destination]:
    """Search destinations by city name."""

    search_term = city.strip()

    if not search_term:
        return []

    statement = (
        select(Destination)
        .where(Destination.city.ilike(f"%{search_term}%"))
        .order_by(Destination.city.asc())
    )

    return list(db.scalars(statement).all())


def get_destination_by_id(
    db: Session,
    destination_id: int,
) -> Destination | None:
    """Return a destination by its ID."""

    return db.get(Destination, destination_id)


def update_destination(
    db: Session,
    destination: Destination,
    destination_data: DestinationUpdate,
) -> Destination:
    """Update an existing destination."""

    update_data = destination_data.model_dump(exclude_unset=True)

    for field in ("city", "country", "latitude", "longitude"):
        if field in update_data and update_data[field] is None:
            raise ValueError(f"{field} cannot be null.")

    for field, value in update_data.items():
        if field == "city" and value is not None:
            value = value.strip()
        elif field == "country" and value is not None:
            value = value.strip()
        elif field == "state" and value is not None:
            value = value.strip() or None

        setattr(destination, field, value)

    if not destination.city or not destination.city.strip():
        raise ValueError("City cannot be empty.")

    if not destination.country or not destination.country.strip():
        raise ValueError("Country cannot be empty.")

    statement = select(Destination).where(
        func.lower(Destination.city) == destination.city.lower(),
        func.lower(Destination.country) == destination.country.lower(),
        Destination.id != destination.id,
        func.lower(Destination.state) == destination.state.lower()
        if destination.state
        else Destination.state.is_(None),
    )

    duplicate = db.scalar(statement)

    if duplicate is not None:
        raise ValueError("This destination already exists.")

    try:
        db.commit()
        db.refresh(destination)
    except Exception:
        db.rollback()
        raise

    return destination


def delete_destination(
    db: Session,
    destination: Destination,
) -> None:
    """Delete a destination if it has no associated trips."""

    if destination.trips:
        raise ValueError(
            "Cannot delete this destination because trips are associated with it."
        )

    try:
        db.delete(destination)
        db.commit()
    except Exception:
        db.rollback()
        raise
