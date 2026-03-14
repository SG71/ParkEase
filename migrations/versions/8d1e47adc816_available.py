"""available

Revision ID: 8d1e47adc816
Revises: 6ee31613decc
Create Date: 2026-03-13 10:33:30.253993

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '8d1e47adc816'
down_revision = '6ee31613decc'
branch_labels = None
depends_on = None


available_status = sa.Enum(
    "ACTIVE",
    "PENDING",
    "BLOCK",
    "DELETE",
    name="available_status"
)

def upgrade():

    available_status.create(op.get_bind(), checkfirst=True)

    op.add_column(
        "floor",
        sa.Column(
            "available",
            available_status,
            nullable=False,
            server_default="ACTIVE"
        )
    )

    op.add_column(
        "lot",
        sa.Column(
            "available",
            available_status,
            nullable=False,
            server_default="ACTIVE"
        )
    )

    op.add_column(
        "spot",
        sa.Column(
            "available",
            available_status,
            nullable=False,
            server_default="ACTIVE"
        )
    )

    op.create_unique_constraint(
        "unique_active_booking_per_spot",
        "booking",
        ["spot_id", "status"]
    )


def downgrade():
    
    op.drop_constraint(
        "unique_active_booking_per_spot",
        "booking",
        type_="unique"
    )

    op.drop_column("spot", "available")
    op.drop_column("lot", "available")
    op.drop_column("floor", "available")

    available_status.drop(op.get_bind(), checkfirst=True)