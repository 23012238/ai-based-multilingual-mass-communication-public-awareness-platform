"""milestone1_schema_updates

Revision ID: 002_milestone1_schema
Revises: 001_initial_schema
Create Date: 2026-08-02

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '002_milestone1_schema'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    # Add D4 demographic & contact columns to audiences table
    with op.batch_alter_table('audiences') as batch_op:
        batch_op.add_column(sa.Column('first_name', sa.String(100), nullable=True))
        batch_op.add_column(sa.Column('last_name', sa.String(100), nullable=True))
        batch_op.add_column(sa.Column('age', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('education', sa.String(100), nullable=True))
        batch_op.add_column(sa.Column('pincode', sa.String(20), nullable=True))
        batch_op.add_column(sa.Column('team', sa.String(255), nullable=True))
        batch_op.add_column(sa.Column('preferred_channel', sa.String(50), nullable=True, server_default='SMS'))
        batch_op.add_column(sa.Column('last_contact_date', sa.DateTime(), nullable=True))

    # Create audit_logs table
    op.create_table(
        'audit_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('campaign_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('campaigns.id', ondelete='CASCADE'), nullable=True),
        sa.Column('actor_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('action', sa.String(100), nullable=False),
        sa.Column('from_status', sa.String(50), nullable=True),
        sa.Column('to_status', sa.String(50), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('CURRENT_TIMESTAMP'))
    )

def downgrade() -> None:
    op.drop_table('audit_logs')
    with op.batch_alter_table('audiences') as batch_op:
        batch_op.drop_column('last_contact_date')
        batch_op.drop_column('preferred_channel')
        batch_op.drop_column('team')
        batch_op.drop_column('pincode')
        batch_op.drop_column('education')
        batch_op.drop_column('age')
        batch_op.drop_column('last_name')
        batch_op.drop_column('first_name')
