"""Add Human Review fields

Revision ID: 003_human_review
Revises: 002_multilingual_comm_schema
Create Date: 2026-08-08 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '003_human_review'
down_revision = '002_multilingual_comm_schema'
branch_labels = None
depends_on = None

def upgrade() -> None:
    # We must handle Enum creation manually for Postgres if using postgres
    # But since tests might use sqlite, we use standard generic ops
    op.add_column('campaigns', sa.Column('ai_generated_text', sa.Text(), nullable=True))
    op.add_column('campaigns', sa.Column('original_text', sa.Text(), nullable=True))
    op.add_column('campaigns', sa.Column('review_status', sa.String(length=50), server_default='AI_DRAFT', nullable=False))
    op.add_column('campaigns', sa.Column('reviewed_by_id', postgresql.UUID(as_uuid=True) if op.get_bind().dialect.name == 'postgresql' else sa.String(), nullable=True))
    op.add_column('campaigns', sa.Column('reviewed_at', sa.DateTime(), nullable=True))
    op.add_column('campaigns', sa.Column('rejection_reason', sa.Text(), nullable=True))
    
    op.create_index(op.f('ix_campaigns_review_status'), 'campaigns', ['review_status'], unique=False)

def downgrade() -> None:
    op.drop_index(op.f('ix_campaigns_review_status'), table_name='campaigns')
    op.drop_column('campaigns', 'rejection_reason')
    op.drop_column('campaigns', 'reviewed_at')
    op.drop_column('campaigns', 'reviewed_by_id')
    op.drop_column('campaigns', 'review_status')
    op.drop_column('campaigns', 'original_text')
    op.drop_column('campaigns', 'ai_generated_text')
