from datetime import datetime, time
from decimal import Decimal

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    Time,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.db.base import Base


class ItineraryItem(Base):
    __tablename__ = "itinerary_items"

    __table_args__ = (
        UniqueConstraint(
            "itinerary_day_id",
            "sequence_number",
            name="uq_itinerary_item_sequence",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    itinerary_day_id: Mapped[int] = mapped_column(
        ForeignKey("itinerary_days.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    place_id: Mapped[int | None] = mapped_column(
        ForeignKey("places.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    activity_name: Mapped[str] = mapped_column(
        String(180),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(Text)

    start_time: Mapped[time | None] = mapped_column(Time)

    end_time: Mapped[time | None] = mapped_column(Time)

    sequence_number: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    estimated_cost: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2),
    )

    currency: Mapped[str] = mapped_column(
        String(10),
        default="INR",
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    itinerary_day = relationship(
        "ItineraryDay",
        back_populates="items",
    )
