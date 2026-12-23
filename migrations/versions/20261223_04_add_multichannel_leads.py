"""add multichannel lead management

Revision ID: 20261223_04
Revises: 20261222_03
"""

from alembic import op
import sqlalchemy as sa


revision = "20261223_04"
down_revision = "20261222_03"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    lead_columns = {column["name"] for column in inspector.get_columns("leads")}
    lead_indexes = {index["name"] for index in inspector.get_indexes("leads")}

    with op.batch_alter_table("leads") as batch_op:
        if "source_channel" not in lead_columns:
            batch_op.add_column(
                sa.Column(
                    "source_channel",
                    sa.String(length=20),
                    nullable=False,
                    server_default="website",
                )
            )
        if "external_lead_id" not in lead_columns:
            batch_op.add_column(
                sa.Column("external_lead_id", sa.String(length=255), nullable=True)
            )
        if "source_campaign" not in lead_columns:
            batch_op.add_column(
                sa.Column(
                    "source_campaign",
                    sa.String(length=255),
                    nullable=False,
                    server_default="",
                )
            )
        if "source_ad_id" not in lead_columns:
            batch_op.add_column(
                sa.Column(
                    "source_ad_id",
                    sa.String(length=255),
                    nullable=False,
                    server_default="",
                )
            )
        if "message" not in lead_columns:
            batch_op.add_column(
                sa.Column("message", sa.Text(), nullable=False, server_default="")
            )
        if "status" not in lead_columns:
            batch_op.add_column(
                sa.Column(
                    "status",
                    sa.String(length=20),
                    nullable=False,
                    server_default="new",
                )
            )
        if "assigned_user_id" not in lead_columns:
            batch_op.add_column(
                sa.Column("assigned_user_id", sa.Integer(), nullable=True)
            )
        if "created_at" not in lead_columns:
            batch_op.add_column(
                sa.Column(
                    "created_at",
                    sa.DateTime(),
                    nullable=False,
                    server_default=sa.text("CURRENT_TIMESTAMP"),
                )
            )
        if "updated_at" not in lead_columns:
            batch_op.add_column(
                sa.Column(
                    "updated_at",
                    sa.DateTime(),
                    nullable=False,
                    server_default=sa.text("CURRENT_TIMESTAMP"),
                )
            )

    op.execute("UPDATE leads SET source_channel = 'website' WHERE source_channel IS NULL")
    op.execute("UPDATE leads SET status = 'new' WHERE status IS NULL")

    if "ix_leads_source_channel" not in lead_indexes:
        op.create_index("ix_leads_source_channel", "leads", ["source_channel"])
    if "ix_leads_status" not in lead_indexes:
        op.create_index("ix_leads_status", "leads", ["status"])
    if "ix_leads_assigned_user_id" not in lead_indexes:
        op.create_index(
            "ix_leads_assigned_user_id", "leads", ["assigned_user_id"]
        )
    if "ix_leads_created_at" not in lead_indexes:
        op.create_index("ix_leads_created_at", "leads", ["created_at"])
    if "uq_leads_source_channel_external_lead_id" not in lead_indexes:
        with op.batch_alter_table("leads") as batch_op:
            batch_op.create_unique_constraint(
                "uq_leads_source_channel_external_lead_id",
                ["source_channel", "external_lead_id"],
            )

    if "lead_activities" not in inspector.get_table_names():
        op.create_table(
            "lead_activities",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "lead_id",
                sa.Integer(),
                sa.ForeignKey("leads.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("activity_type", sa.String(length=30), nullable=False),
            sa.Column("old_status", sa.String(length=20), nullable=True),
            sa.Column("new_status", sa.String(length=20), nullable=True),
            sa.Column("note", sa.Text(), nullable=False, server_default=""),
            sa.Column(
                "user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "created_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.text("CURRENT_TIMESTAMP"),
            ),
        )
        op.create_index("ix_lead_activities_id", "lead_activities", ["id"])
        op.create_index(
            "ix_lead_activities_lead_id", "lead_activities", ["lead_id"]
        )
        op.create_index(
            "ix_lead_activities_activity_type",
            "lead_activities",
            ["activity_type"],
        )
        op.create_index(
            "ix_lead_activities_user_id", "lead_activities", ["user_id"]
        )
        op.create_index(
            "ix_lead_activities_created_at", "lead_activities", ["created_at"]
        )


def downgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if "lead_activities" in inspector.get_table_names():
        op.drop_index("ix_lead_activities_created_at", table_name="lead_activities")
        op.drop_index("ix_lead_activities_user_id", table_name="lead_activities")
        op.drop_index(
            "ix_lead_activities_activity_type", table_name="lead_activities"
        )
        op.drop_index("ix_lead_activities_lead_id", table_name="lead_activities")
        op.drop_index("ix_lead_activities_id", table_name="lead_activities")
        op.drop_table("lead_activities")

    lead_indexes = {
        index["name"] for index in sa.inspect(bind).get_indexes("leads")
    }
    if "uq_leads_source_channel_external_lead_id" in lead_indexes:
        op.drop_index(
            "uq_leads_source_channel_external_lead_id", table_name="leads"
        )
    else:
        with op.batch_alter_table("leads") as batch_op:
            batch_op.drop_constraint(
                "uq_leads_source_channel_external_lead_id",
                type_="unique",
            )
    op.drop_index("ix_leads_created_at", table_name="leads")
    op.drop_index("ix_leads_assigned_user_id", table_name="leads")
    op.drop_index("ix_leads_status", table_name="leads")
    op.drop_index("ix_leads_source_channel", table_name="leads")
    with op.batch_alter_table("leads") as batch_op:
        batch_op.drop_column("updated_at")
        batch_op.drop_column("created_at")
        batch_op.drop_column("assigned_user_id")
        batch_op.drop_column("status")
        batch_op.drop_column("message")
        batch_op.drop_column("source_ad_id")
        batch_op.drop_column("source_campaign")
        batch_op.drop_column("external_lead_id")
        batch_op.drop_column("source_channel")
