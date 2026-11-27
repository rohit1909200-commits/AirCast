from decimal import Decimal

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from backend.models.trip import Trip
from backend.models.trip_expense import TripExpense


TRIP_BUDGET_CURRENCY = "INR"
AUTO_ESTIMATE_PREFIX = "AirCast estimate:"

# Approximate INR rates per person per day.
# Accommodation is calculated per room per night (2 people per room).
ESTIMATE_RATES = {
    "budget": {
        "food": 400,
        "accommodation": 1200,
        "places": 150,
        "transportation": 250,
    },
    "standard": {
        "food": 700,
        "accommodation": 2500,
        "places": 350,
        "transportation": 500,
    },
    "premium": {
        "food": 1200,
        "accommodation": 5000,
        "places": 800,
        "transportation": 1000,
    },
}

CATEGORY_NAMES = {
    "food": "Food and Dining",
    "accommodation": "Accommodation",
    "places": "Sightseeing and Activities",
    "transportation": "Transportation",
}


def _get_owned_trip(db: Session, trip_id: int, user_id: int) -> Trip:
    trip = db.scalar(
        select(Trip).where(Trip.id == trip_id, Trip.user_id == user_id)
    )

    if not trip:
        raise LookupError("Trip not found or you do not have access to it.")

    return trip


def _get_expense(db: Session, expense_id: int, user_id: int) -> TripExpense:
    expense = db.scalar(
        select(TripExpense)
        .join(Trip, TripExpense.trip_id == Trip.id)
        .where(
            TripExpense.id == expense_id,
            Trip.user_id == user_id,
        )
    )

    if not expense:
        raise LookupError("Expense not found or you do not have access to it.")

    return expense


def _validate_currency(currency: str) -> None:
    if currency.strip().upper() != TRIP_BUDGET_CURRENCY:
        raise ValueError("Expense currency must be INR because trip budgets use INR.")


def create_expense(db: Session, user_id: int, expense_data: dict) -> TripExpense:
    _get_owned_trip(db, expense_data["trip_id"], user_id)

    expense_data["category"] = expense_data["category"].strip()
    if len(expense_data["category"]) < 2:
        raise ValueError("Expense category must be at least 2 characters.")

    expense_data["currency"] = (
        expense_data.get("currency") or TRIP_BUDGET_CURRENCY
    ).strip().upper()

    _validate_currency(expense_data["currency"])
    expense = TripExpense(**expense_data)

    try:
        db.add(expense)
        db.commit()
        db.refresh(expense)
        return expense
    except Exception:
        db.rollback()
        raise


def generate_trip_estimates(
    db: Session,
    trip_id: int,
    user_id: int,
) -> list[TripExpense]:
    """Generate simple rule-based estimates for selected trip categories."""

    trip = _get_owned_trip(db, trip_id, user_id)

    days = max((trip.end_date - trip.start_date).days + 1, 1)
    nights = max(days - 1, 0)
    travellers = max(trip.travellers, 1)
    rooms = (travellers + 1) // 2

    style = trip.travel_style or "standard"
    rates = ESTIMATE_RATES.get(style, ESTIMATE_RATES["standard"])
    selected = set(trip.expense_categories or [])

    try:
        # Remove only previously generated estimates, not manual expenses.
        db.execute(
            delete(TripExpense).where(
                TripExpense.trip_id == trip_id,
                TripExpense.description.like(f"{AUTO_ESTIMATE_PREFIX}%"),
            )
        )

        generated = []

        for category in selected:
            if category not in CATEGORY_NAMES:
                continue

            if category == "accommodation":
                amount = rates[category] * rooms * nights
            else:
                amount = rates[category] * travellers * days

            if amount <= 0:
                continue

            expense = TripExpense(
                trip_id=trip_id,
                category=CATEGORY_NAMES[category],
                description=(
                    f"{AUTO_ESTIMATE_PREFIX} {style} style, "
                    f"{days} days, {travellers} traveller(s). "
                    "Approximate planning amount."
                ),
                estimated_amount=Decimal(str(amount)),
                actual_amount=None,
                currency=TRIP_BUDGET_CURRENCY,
            )

            db.add(expense)
            generated.append(expense)

        db.commit()

        for expense in generated:
            db.refresh(expense)

        return generated

    except Exception:
        db.rollback()
        raise


def get_trip_expenses(db: Session, trip_id: int, user_id: int) -> list[TripExpense]:
    _get_owned_trip(db, trip_id, user_id)

    return list(
        db.scalars(
            select(TripExpense)
            .where(TripExpense.trip_id == trip_id)
            .order_by(
                TripExpense.expense_date.is_(None),
                TripExpense.expense_date,
                TripExpense.id,
            )
        ).all()
    )


def get_expense_by_id(db: Session, expense_id: int, user_id: int) -> TripExpense:
    return _get_expense(db, expense_id, user_id)


def update_expense(
    db: Session,
    expense: TripExpense,
    expense_data: dict,
) -> TripExpense:
    if "category" in expense_data:
        expense_data["category"] = expense_data["category"].strip()
        if len(expense_data["category"]) < 2:
            raise ValueError("Expense category must be at least 2 characters.")

    if "currency" in expense_data:
        expense_data["currency"] = expense_data["currency"].strip().upper()
        _validate_currency(expense_data["currency"])

    for field, value in expense_data.items():
        setattr(expense, field, value)

    try:
        db.commit()
        db.refresh(expense)
        return expense
    except Exception:
        db.rollback()
        raise


def delete_expense(db: Session, expense: TripExpense) -> None:
    try:
        db.delete(expense)
        db.commit()
    except Exception:
        db.rollback()
        raise


def get_trip_expense_summary(db: Session, trip_id: int, user_id: int) -> dict:
    trip = _get_owned_trip(db, trip_id, user_id)

    result = db.execute(
        select(
            func.coalesce(
                func.sum(TripExpense.estimated_amount),
                Decimal("0.00"),
            ).label("total_estimated"),
            func.coalesce(
                func.sum(TripExpense.actual_amount),
                Decimal("0.00"),
            ).label("total_actual"),
            func.count(TripExpense.id).label("total_expenses"),
        ).where(TripExpense.trip_id == trip_id)
    ).one()

    total_estimated = Decimal(str(result.total_estimated))
    total_actual = Decimal(str(result.total_actual))
    budget = Decimal(str(trip.budget))

    return {
        "trip_id": trip_id,
        "currency": TRIP_BUDGET_CURRENCY,
        "total_estimated": total_estimated,
        "total_actual": total_actual,
        "remaining_budget": budget - total_estimated,
        "total_expenses": result.total_expenses,
    }
