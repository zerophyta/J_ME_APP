"""fix broadcast created_at timezone

Revision ID: 36d0cc8c7113
Revises: f38da4fd01af
Create Date: 2026-12-27 10:36:44.676000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '36d0cc8c7113'
down_revision: Union[str, Sequence[str], None] = 'f38da4fd01af'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("""
        ALTER TABLE broadcasts
        ALTER COLUMN created_at
        TYPE TIMESTAMP WITH TIME ZONE
        USING created_at AT TIME ZONE 'UTC'
    """)


def downgrade() -> None:
    op.execute("""
        ALTER TABLE broadcasts
        ALTER COLUMN created_at
        TYPE TIMESTAMP WITHOUT TIME ZONE
        USING created_at AT TIME ZONE 'UTC'
    """)
