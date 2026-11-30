"""timezone2

Revision ID: 3443f8e0b846
Revises: d93d636ebe90
Create Date: 2026-02-18 19:35:45.477577

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '3443f8e0b846'
down_revision = 'd93d636ebe90'
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column('parking_booking', 'leaving_timestamp', type_=sa.DateTime(timezone=True), existing_type=sa.DateTime(timezone=False), existing_nullable=True)


def downgrade():
    op.alter_column('parking_booking', 'leaving_timestamp', type_=sa.DateTime(timezone=False), existing_type=sa.DateTime(timezone=True), existing_nullable=True)
