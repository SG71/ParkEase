"""Password Length

Revision ID: 3f897b50cd64
Revises: 34704f6f63d6
Create Date: 2026-05-09 11:50:09.420561

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '3f897b50cd64'
down_revision = '34704f6f63d6'
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column(
        'user',
        'password',
        existing_type=sa.String(length=128),
        type_=sa.Text(),
        existing_nullable=False
    )


def downgrade():
    op.alter_column(
        'user',
        'password',
        existing_type=sa.Text(),
        type_=sa.String(length=128),
        existing_nullable=False
    )