"""new constraint

Revision ID: 7b46c47b9e93
Revises: 14b2748c958f
Create Date: 2026-03-05 21:19:23.735872

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '7b46c47b9e93'
down_revision = '14b2748c958f'
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        ALTER TABLE floor
        ALTER COLUMN floor_id TYPE INTEGER
        USING floor_id::integer;
    """)
    op.create_index('idx_lot_location', 'parking_lot', ['location_coordinates'], postgresql_using='gist')
    op.create_index('idx_user_location', 'user', ['current_location'], postgresql_using='gist')

def downgrade():
    op.drop_index('idx_user_location', table_name='user')
    op.drop_index('idx_lot_location', table_name='parking_lot')
    op.execute("""
        ALTER TABLE floor
        ALTER COLUMN floor_id TYPE VARCHAR
        USING floor_id::varchar;
    """)
