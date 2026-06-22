"""add updated_at to comment

Revision ID: 4e421a2428ae
Revises: 24f717a9f9e0
Create Date: 2026-06-20 11:49:49.772574

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4e421a2428ae'
down_revision: Union[str, Sequence[str], None] = '24f717a9f9e0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.add_column(
        "comments",
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=True,
        )
    )
    op.execute(
        "UPDATE comments SET updated_at = created_at WHERE updated_at IS NULL"
    )
    op.alter_column(
        "comments",
        "updated_at",
        nullable=False,
    )


def downgrade() -> None:
    op.drop_column("comments", "updated_at")