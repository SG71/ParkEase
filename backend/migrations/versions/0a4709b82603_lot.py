"""lot

Revision ID: 0a4709b82603
Revises: 7f4aa84a471f
Create Date: 2026-02-20 20:42:48.265010

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '0a4709b82603'
down_revision = '7f4aa84a471f'
branch_labels = None
depends_on = None


def upgrade():
    op.drop_column('parking_lot', 'total_no_of_spots')


def downgrade():
    op.add_column('parking_lot', sa.Column('total_no_of_spots', sa.Integer(), nullable=False))
