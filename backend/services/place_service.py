from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from backend.models.destination import Destination
from backend.models.place import Place
from backend.schemas.place import PlaceCreate, PlaceUpdate


def create_place(
    db: Session,
    place_data: PlaceCreate,
) -> Place:
    """Create a place after validating its destination and uniqueness."""

    destination = db.get(
        Destination,
        place_data.destination_id,
    )

    if destination is None:
        raise ValueError("Destination not found.")

    duplicate_statement = select(Place).where(
        Place.destination_id == place_data.destination_id,
        func.lower(Place.name) == place_data.name.strip().lower(),
    )

    duplicate = db.scalar(duplicate_statement)

    if duplicate is not None:
        raise ValueError(
            "A place with this name already exists for this destination."
        )

    place = Place(
        **place_data.model_dump(exclude={"name"}),
        name=place_data.name.strip(),
    )

    db.add(place)

    try:
        db.commit()
        db.refresh(place)
    except Exception:
        db.rollback()
        raise

    return place


def get_places(
    db: Session,
    destination_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Place]:
    """Return active places, optionally filtered by destination."""

    statement = select(Place).where(
        Place.is_active.is_(True)
    )

    if destination_id is not None:
        statement = statement.where(
            Place.destination_id == destination_id
        )

    statement = (
        statement
        .order_by(Place.name.asc())
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def search_places(
    db: Session,
    query: str,
    destination_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Place]:
    """Search active places by name, category, or description."""

    search_term = f"%{query.strip()}%"

    statement = select(Place).where(
        Place.is_active.is_(True),
        or_(
            Place.name.ilike(search_term),
            Place.category.ilike(search_term),
            Place.description.ilike(search_term),
        ),
    )

    if destination_id is not None:
        statement = statement.where(
            Place.destination_id == destination_id
        )

    statement = (
        statement
        .order_by(Place.name.asc())
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def get_place_by_id(
    db: Session,
    place_id: int,
) -> Place | None:
    """Find a place by its ID."""

    place = db.get(Place, place_id)

    if place is None or not place.is_active:
        return None

    return place


def update_place(
    db: Session,
    place: Place,
    place_data: PlaceUpdate,
) -> Place:
    """Update place details after validating related records."""

    update_data = place_data.model_dump(exclude_unset=True)

    if "destination_id" in update_data:
        destination_id = update_data["destination_id"]

        if destination_id is None:
            raise ValueError("Destination ID cannot be null.")

        if db.get(Destination, destination_id) is None:
            raise ValueError("Destination not found.")

    if "name" in update_data:
        name = update_data["name"]

        if name is None:
            raise ValueError("Place name cannot be null.")

        update_data["name"] = name.strip()

    if "category" in update_data:
        if update_data["category"] is None:
            raise ValueError("Place category cannot be null.")

    if "currency" in update_data:
        if update_data["currency"] is None:
            raise ValueError("Currency cannot be null.")

    if "is_active" in update_data:
        if update_data["is_active"] is None:
            raise ValueError("Active status cannot be null.")

    new_destination_id = update_data.get(
        "destination_id",
        place.destination_id,
    )

    new_name = update_data.get("name", place.name)

    if "name" in update_data or "destination_id" in update_data:
        duplicate_statement = select(Place).where(
            Place.id != place.id,
            Place.destination_id == new_destination_id,
            func.lower(Place.name) == new_name.lower(),
        )

        duplicate = db.scalar(duplicate_statement)

        if duplicate is not None:
            raise ValueError(
                "A place with this name already exists for this destination."
            )

    for field, value in update_data.items():
        setattr(place, field, value)

    try:
        db.commit()
        db.refresh(place)
    except Exception:
        db.rollback()
        raise

    return place


def delete_place(
    db: Session,
    place: Place,
) -> None:
    """Permanently delete a place."""

    try:
        db.delete(place)
        db.commit()
    except Exception:
        db.rollback()
        raise
