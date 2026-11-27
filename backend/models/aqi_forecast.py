from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.db.base import Base


class AQIForecast(Base):
    __tablename__ = "aqi_forecasts"

    __table_args__ = (
        UniqueConstraint(
            "destination_id",
            "forecast_for",
            "generated_at",
            "source",
            name="uq_aqi_forecast_run",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    destination_id: Mapped[int] = mapped_column(
        ForeignKey("destinations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    forecast_for: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        index=True,
    )

    aqi_value: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2),
        nullable=True,
    )

    aqi_scale: Mapped[str | None] = mapped_column(String(40))

    source: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    model_name: Mapped[str | None] = mapped_column(String(120))

    model_version: Mapped[str | None] = mapped_column(String(80))

    forecast_horizon_days: Mapped[int | None] = mapped_column(Integer)

    confidence_note: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
