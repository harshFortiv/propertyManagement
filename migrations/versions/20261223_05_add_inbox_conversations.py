"""add omnichannel inbox conversations and messages

Revision ID: 20261223_05
Revises: 20261223_04
"""

from alembic import op
import sqlalchemy as sa


revision = "20261223_05"
down_revision = "20261223_04"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table_names = set(inspector.get_table_names())

    if "conversations" not in table_names:
        op.create_table(
            "conversations",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "lead_id",
                sa.Integer(),
                sa.ForeignKey("leads.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column("source_channel", sa.String(length=20), nullable=False),
            sa.Column(
                "external_conversation_id", sa.String(length=255), nullable=True
            ),
            sa.Column(
                "assigned_user_id",
                sa.Integer(),
                sa.ForeignKey("users.id", ondelete="SET NULL"),
                nullable=True,
            ),
            sa.Column(
                "status",
                sa.String(length=20),
                nullable=False,
                server_default="open",
            ),
            sa.Column(
                "is_read",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),
            sa.Column(
                "is_starred",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),
            sa.Column(
                "is_archived",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),
            sa.Column("last_message_at", sa.DateTime(), nullable=True),
            sa.Column(
                "created_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.text("CURRENT_TIMESTAMP"),
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.text("CURRENT_TIMESTAMP"),
            ),
            sa.UniqueConstraint(
                "source_channel",
                "external_conversation_id",
                name="uq_conversations_channel_external_id",
            ),
        )
        op.create_index("ix_conversations_id", "conversations", ["id"])
        op.create_index(
            "ix_conversations_lead_id", "conversations", ["lead_id"]
        )
        op.create_index(
            "ix_conversations_source_channel",
            "conversations",
            ["source_channel"],
        )
        op.create_index(
            "ix_conversations_assigned_user_id",
            "conversations",
            ["assigned_user_id"],
        )
        op.create_index(
            "ix_conversations_status", "conversations", ["status"]
        )
        op.create_index(
            "ix_conversations_is_read", "conversations", ["is_read"]
        )
        op.create_index(
            "ix_conversations_is_starred", "conversations", ["is_starred"]
        )
        op.create_index(
            "ix_conversations_is_archived", "conversations", ["is_archived"]
        )
        op.create_index(
            "ix_conversations_last_message_at",
            "conversations",
            ["last_message_at"],
        )
        op.create_index(
            "ix_conversations_created_at", "conversations", ["created_at"]
        )

    if "messages" not in table_names:
        op.create_table(
            "messages",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column(
                "conversation_id",
                sa.Integer(),
                sa.ForeignKey("conversations.id", ondelete="CASCADE"),
                nullable=False,
            ),
            sa.Column(
                "external_message_id", sa.String(length=255), nullable=True
            ),
            sa.Column("sender_type", sa.String(length=20), nullable=False),
            sa.Column(
                "sender_name",
                sa.String(length=180),
                nullable=False,
                server_default="",
            ),
            sa.Column(
                "message_type",
                sa.String(length=20),
                nullable=False,
                server_default="text",
            ),
            sa.Column(
                "content", sa.Text(), nullable=False, server_default=""
            ),
            sa.Column(
                "attachment_url", sa.String(length=1000), nullable=True
            ),
            sa.Column(
                "delivery_status",
                sa.String(length=20),
                nullable=False,
                server_default="pending",
            ),
            sa.Column(
                "is_read",
                sa.Boolean(),
                nullable=False,
                server_default=sa.false(),
            ),
            sa.Column(
                "created_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.text("CURRENT_TIMESTAMP"),
            ),
            sa.UniqueConstraint(
                "conversation_id",
                "external_message_id",
                name="uq_messages_conversation_external_id",
            ),
        )
        op.create_index("ix_messages_id", "messages", ["id"])
        op.create_index(
            "ix_messages_conversation_id", "messages", ["conversation_id"]
        )
        op.create_index(
            "ix_messages_sender_type", "messages", ["sender_type"]
        )
        op.create_index(
            "ix_messages_delivery_status", "messages", ["delivery_status"]
        )
        op.create_index("ix_messages_is_read", "messages", ["is_read"])
        op.create_index("ix_messages_created_at", "messages", ["created_at"])


def downgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    table_names = set(inspector.get_table_names())
    if "messages" in table_names:
        op.drop_index("ix_messages_created_at", table_name="messages")
        op.drop_index("ix_messages_is_read", table_name="messages")
        op.drop_index("ix_messages_delivery_status", table_name="messages")
        op.drop_index("ix_messages_sender_type", table_name="messages")
        op.drop_index("ix_messages_conversation_id", table_name="messages")
        op.drop_index("ix_messages_id", table_name="messages")
        op.drop_table("messages")
    if "conversations" in table_names:
        op.drop_index(
            "ix_conversations_created_at", table_name="conversations"
        )
        op.drop_index(
            "ix_conversations_last_message_at", table_name="conversations"
        )
        op.drop_index(
            "ix_conversations_is_archived", table_name="conversations"
        )
        op.drop_index(
            "ix_conversations_is_starred", table_name="conversations"
        )
        op.drop_index("ix_conversations_is_read", table_name="conversations")
        op.drop_index("ix_conversations_status", table_name="conversations")
        op.drop_index(
            "ix_conversations_assigned_user_id", table_name="conversations"
        )
        op.drop_index(
            "ix_conversations_source_channel", table_name="conversations"
        )
        op.drop_index("ix_conversations_lead_id", table_name="conversations")
        op.drop_index("ix_conversations_id", table_name="conversations")
        op.drop_table("conversations")
