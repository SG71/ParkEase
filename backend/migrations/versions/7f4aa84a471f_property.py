"""property

Revision ID: 7f4aa84a471f
Revises: bd19a03bb4ff
Create Date: 2026-02-20 12:13:16.561920

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '7f4aa84a471f'
down_revision = 'bd19a03bb4ff'
branch_labels = None
depends_on = None


def upgrade():
    op.drop_column('parking_booking', 'total_cost')
    op.drop_column('parking_booking', 'total_hour')


def downgrade():
    op.add_column('parking_booking', sa.Column('total_hour', sa.Interval, nullable=True))
    op.add_column('parking_booking', sa.Column('total_cost', sa.Numeric(10, 2), nullable=True))
