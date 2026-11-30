"""Coordinates

Revision ID: 14b2748c958f
Revises: 0a4709b82603
Create Date: 2026-03-02 20:03:47.184009

"""
from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geography


# revision identifiers, used by Alembic.
revision = '14b2748c958f'
down_revision = '0a4709b82603'
branch_labels = None
depends_on = None


def upgrade():
    # Add the geography column (GeoAlchemy2 handles the PostGIS type)
    op.add_column('user', sa.Column('current_location', Geography(geometry_type='POINT', srid=4326), nullable=True))
    op.add_column('user', sa.Column('location_permission_granted', sa.Boolean(), nullable=True))
    op.add_column('user', sa.Column('last_location_update', sa.DateTime(), nullable=True))
    op.add_column('user', sa.Column('user_type', sa.String(length=1), nullable=False))
    op.add_column('parking_lot', sa.Column('location_coordinates', Geography(geometry_type='POINT', srid=4326), nullable=True))

def downgrade():
    op.drop_column('parking_lot', 'location_coordinates')
    op.drop_column('user', 'user_type')
    op.drop_column('user', 'last_location_update')
    op.drop_column('user', 'location_permission_granted')
    op.drop_column('user', 'current_location')
