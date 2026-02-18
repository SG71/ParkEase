"""New Update

Revision ID: e4a29ff9cb03
Revises: 755d775e616c
Create Date: 2026-02-17 12:43:26.012004

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'e4a29ff9cb03'
down_revision = '755d775e616c'
branch_labels = None
depends_on = None


def upgrade():
    # Drop old booking tables
    op.drop_table('reserve_parking_spot')
    op.drop_table('parking_booking_archive')

    # Create Floor table
    op.create_table(
        'floor',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('parking_lot_id', sa.Integer(), sa.ForeignKey('parking_lot.id', ondelete='CASCADE'), nullable=False),
        sa.Column('floor_id', sa.String(), nullable=False),
        sa.UniqueConstraint('parking_lot_id', 'floor_id', name='unique_floor_per_lot')
    )

    # Update ParkingSpot table: add floor_id FK and unique constraint
    with op.batch_alter_table('parking_spot') as batch_op:
        batch_op.add_column(sa.Column('floor_id', sa.Integer(), nullable=False))
        batch_op.create_foreign_key('parking_spot_floor_id_fkey', 'floor', ['floor_id'], ['id'], ondelete='CASCADE')
        batch_op.create_unique_constraint('unique_spot_per_floor', ['floor_id', 'spot_id'])

    # Create ParkingBooking table
    op.create_table(
        'parking_booking',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('spot_id', sa.Integer(), sa.ForeignKey('parking_spot.id'), nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('user.id'), nullable=False),
        sa.Column('parking_timestamp', postgresql.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('leaving_timestamp', postgresql.TIMESTAMP(timezone=True), nullable=True),
        sa.Column('cost_per_unit', sa.Numeric(10, 2), nullable=False),
        sa.Column('total_cost', sa.Numeric(10, 2), nullable=True),
        sa.Column('status', sa.String(), server_default='ACTIVE')
    )


def downgrade():
    op.drop_table('parking_booking')

    # Remove floor_id from ParkingSpot
    with op.batch_alter_table('parking_spot') as batch_op:
        batch_op.drop_constraint('unique_spot_per_floor', type_='unique')
        batch_op.drop_constraint('parking_spot_floor_id_fkey', type_='foreignkey')
        batch_op.drop_column('floor_id')

    # Drop Floor table
    op.drop_table('floor')

    op.create_table(
        'parking_booking_archive',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('spot_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('lot_id', sa.Integer(), nullable=False),
        sa.Column('parking_timestamp', postgresql.TIMESTAMP(), server_default=sa.text('now()'), nullable=False),
        sa.Column('leaving_timestamp', postgresql.TIMESTAMP(), nullable=True),
        sa.Column('parking_cost_per_unit_time', sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(['lot_id'], ['parking_lot.id']),
        sa.ForeignKeyConstraint(['user_id'], ['user.id']),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_table(
        'reserve_parking_spot',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('spot_id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('lot_id', sa.Integer(), nullable=False),
        sa.Column('parking_timestamp', postgresql.TIMESTAMP(), server_default=sa.text('now()'), nullable=False),
        sa.Column('parking_cost_per_unit_time', sa.Float(), nullable=False),
        sa.ForeignKeyConstraint(['lot_id'], ['parking_lot.id']),
        sa.ForeignKeyConstraint(['user_id'], ['user.id']),
        sa.PrimaryKeyConstraint('id')
    )
