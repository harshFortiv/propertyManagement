"""add buyer feedback

Revision ID: 20261222_01
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "20261222_01"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "buyer_feedback" in inspector.get_table_names():
        return
    op.create_table(
        "buyer_feedback",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("buyer_key", sa.String(length=180), nullable=False),
        sa.Column("property_id", sa.Integer(), sa.ForeignKey("properties.id"), nullable=False),
        sa.Column("lead_id", sa.Integer(), sa.ForeignKey("leads.id"), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("property_type", sa.String(length=40), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_buyer_feedback_buyer_key", "buyer_feedback", ["buyer_key"])
    op.create_index("ix_buyer_feedback_property_id", "buyer_feedback", ["property_id"])
    op.create_index("ix_buyer_feedback_status", "buyer_feedback", ["status"])


def downgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "buyer_feedback" not in inspector.get_table_names():
        return
    op.drop_index("ix_buyer_feedback_status", table_name="buyer_feedback")
    op.drop_index("ix_buyer_feedback_property_id", table_name="buyer_feedback")
    op.drop_index("ix_buyer_feedback_buyer_key", table_name="buyer_feedback")
    op.drop_table("buyer_feedback")
