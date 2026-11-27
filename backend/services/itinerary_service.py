from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.models.itinerary_day import ItineraryDay
from backend.models.itinerary_item import ItineraryItem
from backend.models.place import Place
from backend.models.trip import Trip
from backend.schemas.itinerary import (
    ItineraryDayCreate,
    ItineraryDayUpdate,
    ItineraryItemCreate,
    ItineraryItemUpdate,
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def _get_owned_trip(
    db: Session,
    trip_id: int,
    user_id: int,
) -> Trip | None:
    """Return a trip only if it belongs to the user."""

    statement = select(Trip).where(
        Trip.id == trip_id,
        Trip.user_id == user_id,
    )

    return db.scalar(statement)


def _get_owned_day(
    db: Session,
    day_id: int,
    user_id: int,
) -> ItineraryDay | None:
    """Return an itinerary day only if its trip belongs to the user."""

    statement = (
        select(ItineraryDay)
        .join(Trip, ItineraryDay.trip_id == Trip.id)
        .where(
            ItineraryDay.id == day_id,
            Trip.user_id == user_id,
        )
    )

    return db.scalar(statement)


def _validate_day_details(
    trip: Trip,
    day_number: int,
    visit_date,
) -> None:
    """Validate itinerary day number and date against trip dates."""

    trip_duration = (trip.end_date - trip.start_date).days + 1

    if day_number < 1 or day_number > trip_duration:
        raise ValueError(
            f"Day number must be between 1 and {trip_duration}."
        )

    if not trip.start_date <= visit_date <= trip.end_date:
        raise ValueError(
            "Visit date must fall within the trip dates."
        )


def _validate_place(
    db: Session,
    place_id: int | None,
    destination_id: int,
) -> None:
    """Ensure a linked place belongs to the trip destination."""

    if place_id is None:
        return

    place = db.get(Place, place_id)

    if place is None or not place.is_active:
        raise ValueError("Place not found or inactive.")

    if place.destination_id != destination_id:
        raise ValueError(
            "The selected place does not belong to the trip destination."
        )


# ============================================================
# ITINERARY DAY OPERATIONS
# ============================================================

def create_itinerary_day(
    db: Session,
    user_id: int,
    day_data: ItineraryDayCreate,
) -> ItineraryDay:
    """Create a day for a trip owned by the authenticated user."""

    trip = _get_owned_trip(
        db,
        day_data.trip_id,
        user_id,
    )

    if trip is None:
        raise ValueError("Trip not found.")

    _validate_day_details(
        trip,
        day_data.day_number,
        day_data.visit_date,
    )

    existing_day = db.scalar(
        select(ItineraryDay).where(
            ItineraryDay.trip_id == trip.id,
            ItineraryDay.day_number == day_data.day_number,
        )
    )

    if existing_day is not None:
        raise ValueError(
            "This day number already exists for the trip."
        )

    day = ItineraryDay(
        trip_id=trip.id,
        day_number=day_data.day_number,
        visit_date=day_data.visit_date,
        title=day_data.title,
        description=day_data.description,
    )

    try:
        db.add(day)
        db.commit()
        db.refresh(day)
    except IntegrityError as exc:
        db.rollback()
        raise ValueError(
            "An itinerary day with this number already exists."
        ) from exc
    except Exception:
        db.rollback()
        raise

    return day


def get_trip_itinerary_days(
    db: Session,
    trip_id: int,
    user_id: int,
) -> list[ItineraryDay]:
    """Return all itinerary days for an owned trip."""

    trip = _get_owned_trip(db, trip_id, user_id)

    if trip is None:
        raise ValueError("Trip not found.")

    statement = (
        select(ItineraryDay)
        .where(ItineraryDay.trip_id == trip_id)
        .order_by(ItineraryDay.day_number)
    )

    return list(db.scalars(statement).all())


def get_itinerary_day_by_id(
    db: Session,
    day_id: int,
    user_id: int,
) -> ItineraryDay | None:
    """Return a day only if its trip belongs to the user."""

    return _get_owned_day(db, day_id, user_id)


def update_itinerary_day(
    db: Session,
    day: ItineraryDay,
    user_id: int,
    day_data: ItineraryDayUpdate,
) -> ItineraryDay:
    """Update a day after validating its trip dates and ownership."""

    trip = _get_owned_trip(db, day.trip_id, user_id)

    if trip is None:
        raise ValueError("Trip not found.")

    update_data = day_data.model_dump(exclude_unset=True)

    for field in ("day_number", "visit_date"):
        if field in update_data and update_data[field] is None:
            raise ValueError(f"{field} cannot be null.")

    new_day_number = update_data.get(
        "day_number",
        day.day_number,
    )

    new_visit_date = update_data.get(
        "visit_date",
        day.visit_date,
    )

    _validate_day_details(
        trip,
        new_day_number,
        new_visit_date,
    )

    if new_day_number != day.day_number:
        duplicate_day = db.scalar(
            select(ItineraryDay).where(
                ItineraryDay.trip_id == day.trip_id,
                ItineraryDay.day_number == new_day_number,
                ItineraryDay.id != day.id,
            )
        )

        if duplicate_day is not None:
            raise ValueError(
                "This day number already exists for the trip."
            )

    for field, value in update_data.items():
        setattr(day, field, value)

    try:
        db.commit()
        db.refresh(day)
    except IntegrityError as exc:
        db.rollback()
        raise ValueError(
            "An itinerary day with this number already exists."
        ) from exc
    except Exception:
        db.rollback()
        raise

    return day


def delete_itinerary_day(
    db: Session,
    day: ItineraryDay,
) -> None:
    """Delete a day and its associated activities."""

    try:
        db.delete(day)
        db.commit()
    except Exception:
        db.rollback()
        raise


# ============================================================
# ITINERARY ITEM OPERATIONS
# ============================================================

def create_itinerary_item(
    db: Session,
    user_id: int,
    item_data: ItineraryItemCreate,
) -> ItineraryItem:
    """Create an activity inside an owned itinerary day."""

    day = _get_owned_day(
        db,
        item_data.itinerary_day_id,
        user_id,
    )

    if day is None:
        raise ValueError("Itinerary day not found.")

    trip = _get_owned_trip(db, day.trip_id, user_id)

    if trip is None:
        raise ValueError("Trip not found.")

    _validate_place(
        db,
        item_data.place_id,
        trip.destination_id,
    )

    existing_item = db.scalar(
        select(ItineraryItem).where(
            ItineraryItem.itinerary_day_id == day.id,
            ItineraryItem.sequence_number == item_data.sequence_number,
        )
    )

    if existing_item is not None:
        raise ValueError(
            "This sequence number already exists for the itinerary day."
        )

    item = ItineraryItem(
        itinerary_day_id=day.id,
        place_id=item_data.place_id,
        activity_name=item_data.activity_name,
        description=item_data.description,
        start_time=item_data.start_time,
        end_time=item_data.end_time,
        sequence_number=item_data.sequence_number,
        estimated_cost=item_data.estimated_cost,
        currency=item_data.currency,
        notes=item_data.notes,
    )

    try:
        db.add(item)
        db.commit()
        db.refresh(item)
    except IntegrityError as exc:
        db.rollback()
        raise ValueError(
            "An activity with this sequence number already exists."
        ) from exc
    except Exception:
        db.rollback()
        raise

    return item


def get_day_itinerary_items(
    db: Session,
    day_id: int,
    user_id: int,
) -> list[ItineraryItem]:
    """Return activities for an owned itinerary day."""

    day = _get_owned_day(db, day_id, user_id)

    if day is None:
        raise ValueError("Itinerary day not found.")

    statement = (
        select(ItineraryItem)
        .where(ItineraryItem.itinerary_day_id == day_id)
        .order_by(ItineraryItem.sequence_number)
    )

    return list(db.scalars(statement).all())


def get_itinerary_item_by_id(
    db: Session,
    item_id: int,
    user_id: int,
) -> ItineraryItem | None:
    """Return an activity only if its trip belongs to the user."""

    statement = (
        select(ItineraryItem)
        .join(
            ItineraryDay,
            ItineraryItem.itinerary_day_id == ItineraryDay.id,
        )
        .join(
            Trip,
            ItineraryDay.trip_id == Trip.id,
        )
        .where(
            ItineraryItem.id == item_id,
            Trip.user_id == user_id,
        )
    )

    return db.scalar(statement)


def update_itinerary_item(
    db: Session,
    item: ItineraryItem,
    user_id: int,
    item_data: ItineraryItemUpdate,
) -> ItineraryItem:
    """Update an activity after checking ownership and references."""

    day = _get_owned_day(
        db,
        item.itinerary_day_id,
        user_id,
    )

    if day is None:
        raise ValueError("Itinerary day not found.")

    trip = _get_owned_trip(db, day.trip_id, user_id)

    if trip is None:
        raise ValueError("Trip not found.")

    update_data = item_data.model_dump(exclude_unset=True)

    for field in ("activity_name", "sequence_number", "currency"):
        if field in update_data and update_data[field] is None:
            raise ValueError(f"{field} cannot be null.")

    if "activity_name" in update_data:
        update_data["activity_name"] = update_data["activity_name"].strip()
        if not update_data["activity_name"]:
            raise ValueError("Activity name cannot be empty.")

    if "currency" in update_data:
        update_data["currency"] = update_data["currency"].strip()
        if not update_data["currency"]:
            raise ValueError("Currency cannot be empty.")

    new_place_id = update_data.get("place_id", item.place_id)

    _validate_place(
        db,
        new_place_id,
        trip.destination_id,
    )

    new_start_time = update_data.get(
        "start_time",
        item.start_time,
    )

    new_end_time = update_data.get(
        "end_time",
        item.end_time,
    )

    if (
        new_start_time is not None
        and new_end_time is not None
        and new_end_time <= new_start_time
    ):
        raise ValueError(
            "End time must be later than start time."
        )

    new_sequence = update_data.get(
        "sequence_number",
        item.sequence_number,
    )

    if new_sequence != item.sequence_number:
        duplicate_item = db.scalar(
            select(ItineraryItem).where(
                ItineraryItem.itinerary_day_id == item.itinerary_day_id,
                ItineraryItem.sequence_number == new_sequence,
                ItineraryItem.id != item.id,
            )
        )

        if duplicate_item is not None:
            raise ValueError(
                "This sequence number already exists for the itinerary day."
            )

    for field, value in update_data.items():
        setattr(item, field, value)

    try:
        db.commit()
        db.refresh(item)
    except IntegrityError as exc:
        db.rollback()
        raise ValueError(
            "An activity with this sequence number already exists."
        ) from exc
    except Exception:
        db.rollback()
        raise

    return item


def delete_itinerary_item(
    db: Session,
    item: ItineraryItem,
) -> None:
    """Delete an activity from an itinerary day."""

    try:
        db.delete(item)
        db.commit()
    except Exception:
        db.rollback()
        raise
