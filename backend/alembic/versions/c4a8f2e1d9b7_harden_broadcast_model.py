"""Harden broadcast model constraints

Revision ID: c4a8f2e1d9b7
Revises: db2863796e5c
Create Date: 2026-12-24

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c4a8f2e1d9b7"
down_revision: Union[str, Sequence[str], None] = "db2863796e5c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        sa.text(
            "UPDATE broadcasts SET created_at = timezone('utc', now()) "
            "WHERE created_at IS NULL"
        )
    )
    op.alter_column(
        "broadcasts",
        "created_at",
        existing_type=sa.DateTime(timezone=True),
        nullable=False,
        server_default=sa.text("timezone('utc', now())"),
    )

    op.execute(
        sa.text(
            "UPDATE broadcast_recipients SET status = 'delivered' "
            "WHERE status IS NULL"
        )
    )
    op.alter_column(
        "broadcast_recipients",
        "status",
        existing_type=sa.String(length=20),
        nullable=False,
        server_default=sa.text("'delivered'"),
    )
    op.create_unique_constraint(
        "uq_broadcast_recipients_broadcast_recipient",
        "broadcast_recipients",
        ["broadcast_id", "recipient_id"],
    )
    op.create_check_constraint(
        "ck_broadcast_recipients_status",
        "broadcast_recipients",
        "status IN ('delivered', 'read', 'replied')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_broadcast_recipients_status",
        "broadcast_recipients",
        type_="check",
    )
    op.drop_constraint(
        "uq_broadcast_recipients_broadcast_recipient",
        "broadcast_recipients",
        type_="unique",
    )
    op.alter_column(
        "broadcast_recipients",
        "status",
        existing_type=sa.String(length=20),
        nullable=True,
        server_default=None,
    )
    op.alter_column(
        "broadcasts",
        "created_at",
        existing_type=sa.DateTime(timezone=True),
        nullable=True,
        server_default=None,
    )
