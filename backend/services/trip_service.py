
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models.destination import Destination
from backend.models.trip import Trip
from backend.schemas.trip import TripCreate, TripUpdate


def create_trip(
    db: Session,
    user_id: int,
    trip_data: TripCreate,
) -> Trip:
    """Create a trip for the authenticated user."""

    destination = db.get(Destination, trip_data.destination_id)

    if destination is None:
        raise ValueError("Destination not found.")

    trip = Trip(
        user_id=user_id,
        destination_id=trip_data.destination_id,
        start_date=trip_data.start_date,
        end_date=trip_data.end_date,
        travellers=trip_data.travellers,
        budget=trip_data.budget,
        travel_style=trip_data.travel_style,
        expense_categories=trip_data.expense_categories,
    )

    try:
        db.add(trip)
        db.commit()
        db.refresh(trip)
    except Exception:
        db.rollback()
        raise

    return trip


def get_user_trips(
    db: Session,
    user_id: int,
) -> list[Trip]:
    """Return all trips belonging to a specific user."""

    statement = (
        select(Trip)
        .where(Trip.user_id == user_id)
        .order_by(Trip.created_at.desc())
    )

    return list(db.scalars(statement).all())


def get_trip_by_id(
    db: Session,
    trip_id: int,
    user_id: int,
) -> Trip | None:
    """Return a trip only if it belongs to the specified user."""

    statement = select(Trip).where(
        Trip.id == trip_id,
        Trip.user_id == user_id,
    )

    return db.scalar(statement)


def update_trip(
    db: Session,
    trip: Trip,
    trip_data: TripUpdate,
) -> Trip:
    """Update an existing trip."""

    update_data = trip_data.model_dump(exclude_unset=True)

    non_nullable_fields = {
        "destination_id",
        "start_date",
        "end_date",
        "travellers",
        "budget",
        "travel_style",
        "expense_categories",
        "status",
    }

    for field in non_nullable_fields:
        if field in update_data and update_data[field] is None:
            raise ValueError(f"{field} cannot be null.")

    if "status" in update_data:
        cleaned_status = update_data["status"].strip()
        if not cleaned_status:
            raise ValueError("Status cannot be empty.")
        update_data["status"] = cleaned_status

    if (
        "destination_id" in update_data
        and update_data["destination_id"] is not None
    ):
        destination = db.get(
            Destination,
            update_data["destination_id"],
        )

        if destination is None:
            raise ValueError("Destination not found.")

    new_start_date = update_data.get("start_date", trip.start_date)
    new_end_date = update_data.get("end_date", trip.end_date)

    if new_start_date is not None and new_end_date is not None:
        if new_end_date < new_start_date:
            raise ValueError(
                "End date cannot be before start date."
            )

    for field, value in update_data.items():
        setattr(trip, field, value)

    try:
        db.commit()
        db.refresh(trip)
    except Exception:
        db.rollback()
        raise

    return trip


def delete_trip(
    db: Session,
    trip: Trip,
) -> None:
    """Delete an existing trip."""

    try:
        db.delete(trip)
        db.commit()
    except Exception:
        db.rollback()
        raise
