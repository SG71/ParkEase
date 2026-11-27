"""Reconcile current models with the migrated schema.

Revision ID: cda61f8e93ab
Revises: 265fa532b47d
Create Date: 2026-11-27
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect
from sqlalchemy.dialects import postgresql


revision = "cda61f8e93ab"
down_revision = "265fa532b47d"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)

    lot_columns = {column["name"] for column in inspector.get_columns("parking_lot")}
    if "country" not in lot_columns:
        op.add_column(
            "parking_lot",
            sa.Column("country", sa.String(length=2), nullable=True),
        )
        op.execute(
            """
            UPDATE parking_lot AS lot
            SET country = owner.country
            FROM "user" AS owner
            WHERE owner.id = lot.user_id
            """
        )
        missing_country = bind.execute(
            sa.text("SELECT count(*) FROM parking_lot WHERE country IS NULL")
        ).scalar_one()
        if missing_country:
            raise RuntimeError(
                "Could not derive a country for every parking lot; "
                "resolve those rows before upgrading."
            )
        op.alter_column(
            "parking_lot",
            "country",
            existing_type=sa.String(length=2),
            nullable=False,
        )

    spot_columns = {
        column["name"] for column in inspector.get_columns("parking_spot")
    }
    if "parking_lot_id" in spot_columns:
        mismatched_lots = bind.execute(
            sa.text(
                """
                SELECT count(*)
                FROM parking_spot AS spot
                JOIN floor ON floor.id = spot.floor_id
                WHERE spot.parking_lot_id IS DISTINCT FROM floor.parking_lot_id
                """
            )
        ).scalar_one()
        if mismatched_lots:
            raise RuntimeError(
                "Some parking spots reference a lot that differs from their floor; "
                "resolve those rows before removing the redundant column."
            )
        for foreign_key in inspector.get_foreign_keys("parking_spot"):
            if foreign_key["constrained_columns"] == ["parking_lot_id"]:
                op.drop_constraint(
                    foreign_key["name"],
                    "parking_spot",
                    type_="foreignkey",
                )
        op.drop_column("parking_spot", "parking_lot_id")

    booking_columns = {
        column["name"]: column
        for column in inspector.get_columns("parking_booking")
    }
    incomplete_bookings = bind.execute(
        sa.text(
            "SELECT count(*) FROM parking_booking "
            "WHERE status IS NULL OR currency IS NULL OR exchange_rate IS NULL"
        )
    ).scalar_one()
    if incomplete_bookings:
        raise RuntimeError(
            "Some existing bookings lack status or currency data; "
            "resolve them before applying this migration."
        )

    if booking_columns["status"]["nullable"]:
        op.alter_column(
            "parking_booking",
            "status",
            existing_type=postgresql.ENUM(
                "COMPLETED", "ACTIVE", "A", "O", name="booking_status"
            ),
            nullable=False,
        )
    if booking_columns["currency"]["nullable"]:
        op.alter_column(
            "parking_booking",
            "currency",
            existing_type=sa.String(length=3),
            nullable=False,
        )
    if booking_columns["exchange_rate"]["nullable"]:
        op.alter_column(
            "parking_booking",
            "exchange_rate",
            existing_type=sa.Numeric(precision=10, scale=4),
            nullable=False,
        )


def downgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    booking_columns = {
        column["name"]: column
        for column in inspector.get_columns("parking_booking")
    }
    if not booking_columns["exchange_rate"]["nullable"]:
        op.alter_column(
            "parking_booking",
            "exchange_rate",
            existing_type=sa.Numeric(precision=10, scale=4),
            nullable=True,
        )
    if not booking_columns["currency"]["nullable"]:
        op.alter_column(
            "parking_booking",
            "currency",
            existing_type=sa.String(length=3),
            nullable=True,
        )
    if not booking_columns["status"]["nullable"]:
        op.alter_column(
            "parking_booking",
            "status",
            existing_type=postgresql.ENUM(
                "COMPLETED", "ACTIVE", "A", "O", name="booking_status"
            ),
            nullable=True,
        )

    spot_columns = {
        column["name"] for column in inspector.get_columns("parking_spot")
    }
    if "parking_lot_id" not in spot_columns:
        op.add_column(
            "parking_spot",
            sa.Column("parking_lot_id", sa.Integer(), nullable=True),
        )
        op.execute(
            """
            UPDATE parking_spot AS spot
            SET parking_lot_id = floor.parking_lot_id
            FROM floor
            WHERE floor.id = spot.floor_id
            """
        )
        op.alter_column(
            "parking_spot",
            "parking_lot_id",
            existing_type=sa.Integer(),
            nullable=False,
        )
        op.create_foreign_key(
            "parking_spot_parking_lot_id_fkey",
            "parking_spot",
            "parking_lot",
            ["parking_lot_id"],
            ["id"],
        )

    lot_columns = {column["name"] for column in inspector.get_columns("parking_lot")}
    if "country" in lot_columns:
        op.drop_column("parking_lot", "country")
