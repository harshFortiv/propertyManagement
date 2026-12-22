"""add property media

Revision ID: 20261222_02
Revises: 20261222_01
"""

from alembic import op
import sqlalchemy as sa


revision = "20261222_02"
down_revision = "20261222_01"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    if "property_media" in sa.inspect(bind).get_table_names():
        return
    op.create_table(
        "property_media",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("property_id", sa.Integer(), sa.ForeignKey("properties.id", ondelete="CASCADE"), nullable=False),
        sa.Column("file_name", sa.String(length=255), nullable=False),
        sa.Column("original_file_name", sa.String(length=255), nullable=False),
        sa.Column("file_path", sa.String(length=500), nullable=False),
        sa.Column("media_type", sa.String(length=10), nullable=False),
        sa.Column("mime_type", sa.String(length=100), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("is_primary", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("display_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_property_media_id", "property_media", ["id"])
    op.create_index("ix_property_media_property_id", "property_media", ["property_id"])
    op.create_index("ix_property_media_media_type", "property_media", ["media_type"])


def downgrade():
    op.drop_index("ix_property_media_media_type", table_name="property_media")
    op.drop_index("ix_property_media_property_id", table_name="property_media")
    op.drop_index("ix_property_media_id", table_name="property_media")
    op.drop_table("property_media")
