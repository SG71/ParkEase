"""changes

Revision ID: 34704f6f63d6
Revises: 8d1e47adc816
Create Date: 2026-03-19 17:04:40.067824

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '34704f6f63d6'
down_revision = '8d1e47adc816'
branch_labels = None
depends_on = None


def upgrade():

    op.alter_column(
        'parking_lot',
        'city',
        existing_type=sa.String(),
        type_=sa.String(length=100),
        existing_nullable=False
    )

    op.alter_column(
        'parking_lot',
        'state',
        existing_type=sa.String(),
        type_=sa.String(length=100),
        existing_nullable=False
    )

    op.alter_column(
        'parking_lot',
        'address',
        existing_type=sa.String(),
        type_=sa.String(length=255),
        existing_nullable=False
    )

    op.alter_column(
        'parking_lot',
        'pincode',
        existing_type=sa.String(),
        type_=sa.String(length=20),
        existing_nullable=False
    )

    op.alter_column(
        'parking_lot',
        'price',
        existing_type=sa.Float(),
        type_=sa.Numeric(10, 2),
        existing_nullable=False
    )

    op.alter_column(
        'parking_spot',
        'id',
        existing_type=sa.Integer(),
        autoincrement=True,
        existing_nullable=False
    )

    op.alter_column(
        'floor',
        'id',
        existing_type=sa.Integer(),
        autoincrement=True,
        existing_nullable=False
    )

    op.create_index(
        'ix_parking_lot_user_id',
        'parking_lot',
        ['user_id']
    )


def downgrade():

    op.drop_index('ix_parking_lot_user_id', table_name='parking_lot')

    op.alter_column(
        'parking_lot',
        'price',
        existing_type=sa.Numeric(10, 2),
        type_=sa.Float(),
        existing_nullable=False
    )

    op.alter_column(
        'parking_lot',
        'address',
        existing_type=sa.String(length=255),
        type_=sa.String(length=100),
        existing_nullable=False
    )

    op.alter_column(
        'parking_lot',
        'city',
        existing_type=sa.String(length=100),
        type_=sa.String(),
        existing_nullable=False
    )

    op.alter_column(
        'parking_lot',
        'state',
        existing_type=sa.String(length=100),
        type_=sa.String(),
        existing_nullable=False
    )

    op.alter_column(
        'parking_lot',
        'pincode',
        existing_type=sa.String(length=20),
        type_=sa.String(),
        existing_nullable=False
    )

    op.alter_column(
        'floor',
        'id',
        existing_type=sa.Integer(),
        autoincrement=False,
        existing_nullable=False
    )

    op.alter_column(
        'parking_spot',
        'id',
        existing_type=sa.Integer(),
        autoincrement=False,
        existing_nullable=False
    )