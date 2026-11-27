
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    CheckConstraint,
    JSON,
    text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base


DEFAULT_EXPENSE_CATEGORIES = [
    "food",
    "accommodation",
    "places",
    "transportation",
]


class Trip(Base):
    __tablename__ = "trips"

    __table_args__ = (
        CheckConstraint(
            "end_date >= start_date",
            name="ck_trip_valid_dates",
        ),
        CheckConstraint(
            "travellers >= 1",
            name="ck_trip_positive_travellers",
        ),
        CheckConstraint(
            "budget >= 0",
            name="ck_trip_nonnegative_budget",
        ),
        CheckConstraint(
            "travel_style IN ('budget', 'standard', 'premium')",
            name="ck_trip_valid_travel_style",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    destination_id: Mapped[int] = mapped_column(
        ForeignKey("destinations.id"),
        nullable=False,
        index=True,
    )

    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)

    travellers: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    budget: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    travel_style: Mapped[str] = mapped_column(
        String(20),
        default="standard",
        server_default="standard",
        nullable=False,
    )

    expense_categories: Mapped[list] = mapped_column(
        JSON,
        default=lambda: DEFAULT_EXPENSE_CATEGORIES.copy(),
        server_default=text(
            """'["food", "accommodation", "places", "transportation"]'::json"""
        ),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="planned",
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    user = relationship("User", back_populates="trips")
    destination = relationship("Destination", back_populates="trips")
