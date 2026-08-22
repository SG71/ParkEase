"""enum

Revision ID: 265fa532b47d
Revises: 3f897b50cd64
Create Date: 2026-05-19 18:23:12.080840

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '265fa532b47d'
down_revision = '3f897b50cd64'
branch_labels = None
depends_on = None



def upgrade():

    # =========================================================
    # DROP DEFAULTS
    # =========================================================

    op.execute("""
        ALTER TABLE floor
        ALTER COLUMN available DROP DEFAULT;
    """)

    op.execute("""
        ALTER TABLE parking_lot
        ALTER COLUMN available DROP DEFAULT;
    """)

    op.execute("""
        ALTER TABLE parking_spot
        ALTER COLUMN available DROP DEFAULT;
    """)

    op.execute("""
        ALTER TABLE parking_booking
        ALTER COLUMN status DROP DEFAULT;
    """)

    op.execute("""
        ALTER TABLE parking_spot
        ALTER COLUMN status DROP DEFAULT;
    """)

    # =========================================================
    # AVAILABLE STATUS ENUM
    # shared by:
    # floor.available
    # parking_lot.available
    # parking_spot.available
    # =========================================================

    op.execute("""
        ALTER TYPE available_status
        RENAME TO available_status_old;
    """)

    op.execute("""
        CREATE TYPE available_status AS ENUM (
            'ACTIVE',
            'PENDING',
            'BLOCK',
            'DELETE'
        );
    """)

    op.execute("""
        ALTER TABLE floor
        ALTER COLUMN available TYPE available_status
        USING available::text::available_status;
    """)

    op.execute("""
        ALTER TABLE parking_lot
        ALTER COLUMN available TYPE available_status
        USING available::text::available_status;
    """)

    op.execute("""
        ALTER TABLE parking_spot
        ALTER COLUMN available TYPE available_status
        USING available::text::available_status;
    """)

    op.execute("""
        ALTER TABLE floor
        ALTER COLUMN available
        SET DEFAULT 'ACTIVE'::available_status;
    """)

    op.execute("""
        ALTER TABLE parking_lot
        ALTER COLUMN available
        SET DEFAULT 'ACTIVE'::available_status;
    """)

    op.execute("""
        ALTER TABLE parking_spot
        ALTER COLUMN available
        SET DEFAULT 'ACTIVE'::available_status;
    """)

    op.execute("""
        DROP TYPE available_status_old;
    """)

    # =========================================================
    # BOOKING STATUS ENUM
    # shared by:
    # parking_booking.status
    # parking_spot.status
    # =========================================================

    op.execute("""
        ALTER TYPE booking_status_enum
        RENAME TO booking_status_enum_old;
    """)

    op.execute("""
        CREATE TYPE booking_status AS ENUM (
            'COMPLETED',
            'ACTIVE',
            'A',
            'O'
        );
    """)

    # parking_booking.status
    op.execute("""
        ALTER TABLE parking_booking
        ALTER COLUMN status TYPE booking_status
        USING (
            CASE status::text
                WHEN 'BOOKING_COMPLETED' THEN 'COMPLETED'
                WHEN 'BOOKING_ACTIVE' THEN 'ACTIVE'
                WHEN 'SPOT_AVAILABLE' THEN 'A'
                WHEN 'SPOT_BOOKED' THEN 'O'
                ELSE status::text
            END
        )::booking_status;
    """)

    # parking_spot.status
    op.execute("""
        ALTER TABLE parking_spot
        ALTER COLUMN status TYPE booking_status
        USING (
            CASE status::text
                WHEN 'BOOKING_COMPLETED' THEN 'COMPLETED'
                WHEN 'BOOKING_ACTIVE' THEN 'ACTIVE'
                WHEN 'SPOT_AVAILABLE' THEN 'A'
                WHEN 'SPOT_BOOKED' THEN 'O'
                ELSE status::text
            END
        )::booking_status;
    """)

    op.execute("""
        ALTER TABLE parking_booking
        ALTER COLUMN status
        SET DEFAULT 'ACTIVE'::booking_status;
    """)

    op.execute("""
        ALTER TABLE parking_spot
        ALTER COLUMN status
        SET DEFAULT 'A'::booking_status;
    """)

    op.execute("""
        DROP TYPE booking_status_enum_old;
    """)

    # =========================================================
    # USER TYPE ENUM
    # used by:
    # user.user_type
    # =========================================================

    op.execute("""
        ALTER TYPE user_type_enum
        RENAME TO user_type_old;
    """)

    op.execute("""
        CREATE TYPE user_type AS ENUM (
            'U',
            'M',
            'A'
        );
    """)

    op.execute("""
        ALTER TABLE "user"
        ALTER COLUMN user_type TYPE user_type
        USING (
            CASE user_type::text
                WHEN 'PARKING_USER' THEN 'U'
                WHEN 'PARKING_MERCHANT' THEN 'M'
                WHEN 'ADMIN' THEN 'A'
                ELSE user_type::text
            END
        )::user_type;
    """)

    op.execute("""
        DROP TYPE user_type_old;
    """)


def downgrade():
    pass