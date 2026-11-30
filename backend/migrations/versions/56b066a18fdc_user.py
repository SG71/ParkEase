"""user

Revision ID: 56b066a18fdc
Revises: e4a29ff9cb03
Create Date: 2026-02-17 21:29:15.875874

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '56b066a18fdc'
down_revision = 'e4a29ff9cb03'
branch_labels = None
depends_on = None


def upgrade():
    op.create_unique_constraint('uq_user_email', 'user', ['email'])
    op.create_unique_constraint('uq_user_phone_no', 'user', ['phone_no'])

def downgrade():
    op.drop_constraint('uq_user_email', 'user', type_='unique')
    op.drop_constraint('uq_user_phone_no', 'user', type_='unique')
