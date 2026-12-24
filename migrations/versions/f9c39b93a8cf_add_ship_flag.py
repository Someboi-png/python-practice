"""add ship flag

Revision ID: f9c39b93a8cf
Revises: 5fd306fb52fc
Create Date: 2026-12-23 23:59:18.763630

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f9c39b93a8cf'
down_revision: Union[str, Sequence[str], None] = '5fd306fb52fc'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "ships",
        sa.Column("flag", sa.String(), nullable=True)
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("ships", "flag")
