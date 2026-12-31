"""add ship flag

Revision ID: f9c39b93a8cf
Revises: 5fd306fb52fc
Create Date: 2026-12-23 23:59:18.763630

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'f9c39b93a8cf'
down_revision: str | Sequence[str] | None = '5fd306fb52fc'
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "ships",
        sa.Column("flag", sa.String(), nullable=True)
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("ships", "flag")
