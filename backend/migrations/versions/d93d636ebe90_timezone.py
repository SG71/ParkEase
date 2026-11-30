"""timezone

Revision ID: d93d636ebe90
Revises: 5206fe7f9c63
Create Date: 2026-02-18 15:28:21.797220

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'd93d636ebe90'
down_revision = '5206fe7f9c63'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('parking_booking', sa.Column('parking_timezone', sa.String(length=64), server_default=sa.text(" 'UTC' "), nullable=False))

def downgrade():
    op.drop_column('parking_booking', 'parking_timezone')
