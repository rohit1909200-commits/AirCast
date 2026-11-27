from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.db.base import Base


class AQIObservation(Base):
    __tablename__ = "aqi_observations"

    __table_args__ = (
        UniqueConstraint(
            "destination_id",
            "observed_at",
            "source",
            name="uq_aqi_observation_source_time",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    destination_id: Mapped[int] = mapped_column(
        ForeignKey("destinations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )

    aqi_value: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    pm25: Mapped[Decimal | None] = mapped_column(Numeric(10, 3))
    pm10: Mapped[Decimal | None] = mapped_column(Numeric(10, 3))
    no2: Mapped[Decimal | None] = mapped_column(Numeric(10, 3))
    so2: Mapped[Decimal | None] = mapped_column(Numeric(10, 3))
    co: Mapped[Decimal | None] = mapped_column(Numeric(10, 3))
    o3: Mapped[Decimal | None] = mapped_column(Numeric(10, 3))

    aqi_scale: Mapped[str | None] = mapped_column(String(40))
    source: Mapped[str] = mapped_column(String(100), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
