"""user and lot

Revision ID: b96fcd79bbf4
Revises: 7b46c47b9e93
Create Date: 2026-03-06 10:46:20.416024

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b96fcd79bbf4'
down_revision = '7b46c47b9e93'
branch_labels = None
depends_on = None

user_type_enum = sa.Enum(
    "PARKING_USER",
    "PARKING_MERCHANT",
    "ADMIN",
    name="user_type_enum"
)

def upgrade():

    user_type_enum.create(op.get_bind(), checkfirst=True)

    op.alter_column(
        "user",
        "user_type",
        existing_type=sa.String(length=1),
        type_=user_type_enum,
        postgresql_using="user_type::user_type_enum",
        nullable=False
    )

    op.add_column("parking_lot", sa.Column("user_id", sa.Integer(), nullable=False))

    op.create_foreign_key("fk_parking_lot_user", "parking_lot", "user", ["user_id"], ["id"], ondelete="CASCADE")


def downgrade():

    op.drop_constraint("fk_parking_lot_user", "parking_lot", type_="foreignkey")

    op.drop_column("parking_lot", "user_id")

    op.alter_column(
        "user",
        "user_type",
        existing_type=user_type_enum,
        type_=sa.String(length=1),
        postgresql_using="user_type::text"
    )

    user_type_enum.drop(op.get_bind(), checkfirst=True)
