from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.db.base import Base


class Place(Base):
    __tablename__ = "places"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    destination_id: Mapped[int] = mapped_column(
        ForeignKey("destinations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(180),
        nullable=False,
    )

    category: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(Text)

    address: Mapped[str | None] = mapped_column(String(300))

    latitude: Mapped[float | None] = mapped_column()

    longitude: Mapped[float | None] = mapped_column()

    entry_fee: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
    )

    currency: Mapped[str] = mapped_column(
        String(10),
        default="INR",
        nullable=False,
    )

    best_time_to_visit: Mapped[str | None] = mapped_column(
        String(150),
    )

    estimated_visit_hours: Mapped[Decimal | None] = mapped_column(
        Numeric(4, 2),
    )

    source: Mapped[str | None] = mapped_column(String(100))

    source_url: Mapped[str | None] = mapped_column(String(500))

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
