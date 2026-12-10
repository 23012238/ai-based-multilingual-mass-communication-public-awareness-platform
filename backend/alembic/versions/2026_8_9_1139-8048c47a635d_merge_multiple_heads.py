"""Merge multiple heads

Revision ID: 8048c47a635d
Revises: ('002_milestone1_schema', '003_human_review')
Create Date: 2026-08-09 11:39:19.287458

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8048c47a635d'
down_revision: Union[str, None] = ('002_milestone1_schema', '003_human_review')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
