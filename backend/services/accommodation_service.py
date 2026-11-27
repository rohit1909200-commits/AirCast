from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from backend.models.accommodation import Accommodation
from backend.models.destination import Destination
from backend.schemas.accommodation import (
    AccommodationCreate,
    AccommodationUpdate,
)


def create_accommodation(
    db: Session,
    accommodation_data: AccommodationCreate,
) -> Accommodation:
    """Create accommodation after validating destination and uniqueness."""

    destination = db.get(
        Destination,
        accommodation_data.destination_id,
    )

    if destination is None:
        raise ValueError("Destination not found.")

    duplicate_statement = select(Accommodation).where(
        Accommodation.destination_id == accommodation_data.destination_id,
        func.lower(Accommodation.name)
        == accommodation_data.name.strip().lower(),
    )

    if db.scalar(duplicate_statement) is not None:
        raise ValueError(
            "An accommodation with this name already exists "
            "for this destination."
        )

    accommodation = Accommodation(
        **accommodation_data.model_dump(exclude={"name"}),
        name=accommodation_data.name.strip(),
    )

    db.add(accommodation)

    try:
        db.commit()
        db.refresh(accommodation)
    except Exception:
        db.rollback()
        raise

    return accommodation


def get_accommodations(
    db: Session,
    destination_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Accommodation]:
    """Return active accommodation records."""

    statement = select(Accommodation).where(
        Accommodation.is_active.is_(True)
    )

    if destination_id is not None:
        statement = statement.where(
            Accommodation.destination_id == destination_id
        )

    statement = (
        statement
        .order_by(Accommodation.name.asc())
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def search_accommodations(
    db: Session,
    query: str,
    destination_id: int | None = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Accommodation]:
    """Search accommodation by name, type, or description."""

    search_term = f"%{query.strip()}%"

    statement = select(Accommodation).where(
        Accommodation.is_active.is_(True),
        or_(
            Accommodation.name.ilike(search_term),
            Accommodation.accommodation_type.ilike(search_term),
            Accommodation.description.ilike(search_term),
        ),
    )

    if destination_id is not None:
        statement = statement.where(
            Accommodation.destination_id == destination_id
        )

    statement = (
        statement
        .order_by(Accommodation.name.asc())
        .offset(skip)
        .limit(limit)
    )

    return list(db.scalars(statement).all())


def get_accommodation_by_id(
    db: Session,
    accommodation_id: int,
) -> Accommodation | None:
    """Find an active accommodation record by ID."""

    accommodation = db.get(
        Accommodation,
        accommodation_id,
    )

    if accommodation is None or not accommodation.is_active:
        return None

    return accommodation


def update_accommodation(
    db: Session,
    accommodation: Accommodation,
    accommodation_data: AccommodationUpdate,
) -> Accommodation:
    """Update accommodation after validating related records."""

    update_data = accommodation_data.model_dump(
        exclude_unset=True
    )

    if "destination_id" in update_data:
        destination_id = update_data["destination_id"]

        if destination_id is None:
            raise ValueError("Destination ID cannot be null.")

        if db.get(Destination, destination_id) is None:
            raise ValueError("Destination not found.")

    for field in ("name", "accommodation_type", "currency", "is_active"):
        if field in update_data and update_data[field] is None:
            raise ValueError(f"{field} cannot be null.")

    if "name" in update_data:
        update_data["name"] = update_data["name"].strip()

    if "accommodation_type" in update_data:
        update_data["accommodation_type"] = (
            update_data["accommodation_type"].strip()
        )

    new_destination_id = update_data.get(
        "destination_id",
        accommodation.destination_id,
    )

    new_name = update_data.get(
        "name",
        accommodation.name,
    )

    if "name" in update_data or "destination_id" in update_data:
        duplicate_statement = select(Accommodation).where(
            Accommodation.id != accommodation.id,
            Accommodation.destination_id == new_destination_id,
            func.lower(Accommodation.name) == new_name.lower(),
        )

        if db.scalar(duplicate_statement) is not None:
            raise ValueError(
                "An accommodation with this name already exists "
                "for this destination."
            )

    for field, value in update_data.items():
        setattr(accommodation, field, value)

    try:
        db.commit()
        db.refresh(accommodation)
    except Exception:
        db.rollback()
        raise

    return accommodation


def delete_accommodation(
    db: Session,
    accommodation: Accommodation,
) -> None:
    """Permanently delete an accommodation record."""

    try:
        db.delete(accommodation)
        db.commit()
    except Exception:
        db.rollback()
        raise
