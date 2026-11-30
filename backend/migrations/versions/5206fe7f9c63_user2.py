"""User2

Revision ID: 5206fe7f9c63
Revises: 56b066a18fdc
Create Date: 2026-02-18 11:11:21.538590

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '5206fe7f9c63'
down_revision = '56b066a18fdc'
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column('user', 'phone_no', existing_type=sa.String(length=15), type_=sa.String(length=20), existing_nullable=False)
    op.add_column('user', sa.Column('country', sa.String(length=2), nullable=False))


def downgrade():
    op.drop_column('user', 'country')
    op.alter_column('user', 'phone_no', existing_type=sa.String(length=20), type_=sa.String(length=15), existing_nullable=False)

