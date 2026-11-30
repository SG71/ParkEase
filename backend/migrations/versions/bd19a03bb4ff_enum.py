"""Enum

Revision ID: bd19a03bb4ff
Revises: 3443f8e0b846
Create Date: 2026-02-20 10:59:01.580993

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from enum import Enum

# revision identifiers, used by Alembic.
revision = 'bd19a03bb4ff'
down_revision = '3443f8e0b846'
branch_labels = None
depends_on = None


booking_status_enum = postgresql.ENUM(
    'COMPLETED',
    'ACTIVE',
    name='booking_status_enum'
)

spot_booking_status_enum = postgresql.ENUM(
    'A',
    'O',
    name='spot_booking_status'
)


def upgrade():
    bind = op.get_bind()

    booking_status_enum.create(bind, checkfirst=True)
    spot_booking_status_enum.create(bind, checkfirst=True)

    # Drop existing default
    op.execute("""
        ALTER TABLE parking_booking
        ALTER COLUMN status DROP DEFAULT
    """)

    # Convert column type
    op.alter_column(
        'parking_booking',
        'status',
        type_=booking_status_enum,
        existing_type=sa.String(),
        postgresql_using="status::text::booking_status_enum"
    )

    # Re-apply default
    op.execute("""
        ALTER TABLE parking_booking
        ALTER COLUMN status SET DEFAULT 'ACTIVE'
    """)

    op.execute("""
        ALTER TABLE parking_spot
        ALTER COLUMN status DROP DEFAULT
    """)

    op.alter_column(
        'parking_spot',
        'status',
        type_=spot_booking_status_enum,
        existing_type=sa.String(),
        postgresql_using="status::text::spot_booking_status"
    )

    op.execute("""
        ALTER TABLE parking_spot
        ALTER COLUMN status SET DEFAULT 'A'
    """)

    # Add total_hour column
    op.add_column(
        'parking_booking',
        sa.Column('total_hour', sa.Interval(), nullable=True)
    )


def downgrade():
    bind = op.get_bind()

    # Remove total_hour
    op.drop_column('parking_booking', 'total_hour')

    # Convert booking status back to String
    op.execute("""
        ALTER TABLE parking_booking
        ALTER COLUMN status DROP DEFAULT
    """)

    op.alter_column(
        'parking_booking',
        'status',
        type_=sa.String(),
        existing_type=booking_status_enum
    )

    op.execute("""
        ALTER TABLE parking_booking
        ALTER COLUMN status SET DEFAULT 'ACTIVE'
    """)

    # Convert spot status back to String
    op.execute("""
        ALTER TABLE parking_spot
        ALTER COLUMN status DROP DEFAULT
    """)

    op.alter_column(
        'parking_spot',
        'status',
        type_=sa.String(),
        existing_type=spot_booking_status_enum
    )

    op.execute("""
        ALTER TABLE parking_spot
        ALTER COLUMN status SET DEFAULT 'A'
    """)

    # Drop ENUM types
    booking_status_enum.drop(bind, checkfirst=True)
    spot_booking_status_enum.drop(bind, checkfirst=True)
