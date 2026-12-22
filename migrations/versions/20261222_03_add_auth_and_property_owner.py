"""add authentication users and property ownership

Revision ID: 20261222_03
Revises: 20261222_02
"""

from alembic import op
import sqlalchemy as sa


revision = "20261222_03"
down_revision = "20261222_02"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "users" not in inspector.get_table_names():
        op.create_table(
            "users",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("full_name", sa.String(180), nullable=False),
            sa.Column("email", sa.String(255), nullable=False),
            sa.Column("phone_number", sa.String(20), nullable=False),
            sa.Column("hashed_password", sa.String(255), nullable=False),
            sa.Column("role", sa.String(20), nullable=False, server_default="user"),
            sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.false()),
            sa.Column("created_at", sa.DateTime(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), nullable=False),
            sa.Column("last_login", sa.DateTime(), nullable=True),
        )
        op.create_index("ix_users_id", "users", ["id"])
        op.create_index("ix_users_email", "users", ["email"], unique=True)
        op.create_index("ix_users_phone_number", "users", ["phone_number"], unique=True)
        op.create_index("ix_users_role", "users", ["role"])
    property_columns = {column["name"] for column in sa.inspect(bind).get_columns("properties")}
    if "owner_id" not in property_columns:
        op.add_column("properties", sa.Column("owner_id", sa.Integer(), nullable=True))
        op.create_index("ix_properties_owner_id", "properties", ["owner_id"])


def downgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "owner_id" in {column["name"] for column in inspector.get_columns("properties")}:
        op.drop_index("ix_properties_owner_id", table_name="properties")
        with op.batch_alter_table("properties") as batch_op:
            batch_op.drop_column("owner_id")
    if "users" in inspector.get_table_names():
        op.drop_index("ix_users_role", table_name="users")
        op.drop_index("ix_users_phone_number", table_name="users")
        op.drop_index("ix_users_email", table_name="users")
        op.drop_index("ix_users_id", table_name="users")
        op.drop_table("users")
