from datetime import date, datetime

from sqlalchemy import (
    Date,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    DateTime,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base


class ItineraryDay(Base):
    __tablename__ = "itinerary_days"

    __table_args__ = (
        UniqueConstraint(
            "trip_id",
            "day_number",
            name="uq_itinerary_trip_day",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    trip_id: Mapped[int] = mapped_column(
        ForeignKey("trips.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    day_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    visit_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    title: Mapped[str | None] = mapped_column(String(180))

    description: Mapped[str | None] = mapped_column(String(1000))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    items = relationship(
        "ItineraryItem",
        back_populates="itinerary_day",
        cascade="all, delete-orphan",
        order_by="ItineraryItem.sequence_number",
    )
