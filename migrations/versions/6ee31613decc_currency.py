"""currency

Revision ID: 6ee31613decc
Revises: b96fcd79bbf4
Create Date: 2026-03-07 04:54:22.878773

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '6ee31613decc'
down_revision = 'b96fcd79bbf4'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('parking_booking', sa.Column('currency', sa.String(length=3), nullable=True))
    op.add_column('parking_booking', sa.Column('exchange_rate', sa.Numeric(10, 4), nullable=True))

def downgrade():
    op.drop_column('parking_booking', 'exchange_rate')
    op.drop_column('parking_booking', 'currency')
