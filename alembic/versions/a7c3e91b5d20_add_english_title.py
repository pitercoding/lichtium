"""add English title

Revision ID: a7c3e91b5d20
Revises: 018c8749207a
Create Date: 2026-12-29
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a7c3e91b5d20"
down_revision: Union[str, Sequence[str], None] = "018c8749207a"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "articles",
        sa.Column("title_en", sa.String(length=500), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("articles", "title_en")
