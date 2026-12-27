"""merge broadcast and call branches

Revision ID: f38da4fd01af
Revises: 3852bf2feb5b, c4a8f2e1d9b7
Create Date: 2026-12-27 10:35:18.183149

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f38da4fd01af'
down_revision: Union[str, Sequence[str], None] = ('3852bf2feb5b', 'c4a8f2e1d9b7')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
