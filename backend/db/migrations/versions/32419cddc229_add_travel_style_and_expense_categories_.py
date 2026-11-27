
"""add travel style and expense categories to trips

Revision ID: 32419cddc229
Revises: cc742c34632e
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "32419cddc229"
down_revision: Union[str, Sequence[str], None] = "cc742c34632e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "trips",
        sa.Column(
            "travel_style",
            sa.String(length=20),
            server_default="standard",
            nullable=False,
        ),
    )

    op.add_column(
        "trips",
        sa.Column(
            "expense_categories",
            sa.JSON(),
            server_default=sa.text(
                '\'["food", "accommodation", "places", "transportation", "shopping"]\'::json'
            ),
            nullable=False,
        ),
    )

    op.create_check_constraint(
        "ck_trip_valid_travel_style",
        "trips",
        "travel_style IN ('budget', 'standard', 'premium')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_trip_valid_travel_style",
        "trips",
        type_="check",
    )

    op.drop_column("trips", "expense_categories")
    op.drop_column("trips", "travel_style")
