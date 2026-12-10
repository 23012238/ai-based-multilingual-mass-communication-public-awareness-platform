"""multilingual_comm_schema

Revision ID: 002_multilingual_comm_schema
Revises: 001_initial_schema
Create Date: 2026-07-26

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '002_multilingual_comm_schema'
down_revision: Union[str, None] = '001_initial_schema'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    # 1. Create Organizations table
    op.create_table(
        'organizations',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('code', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False)
    )
    op.create_index('ix_organizations_name', 'organizations', ['name'], unique=True)
    op.create_index('ix_organizations_code', 'organizations', ['code'], unique=True)

    # 2. Create Roles table
    op.create_table(
        'roles',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.String(255), nullable=True),
        sa.Column('permissions', postgresql.JSON(astext_type=sa.Text()), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False)
    )
    op.create_index('ix_roles_name', 'roles', ['name'], unique=True)

    # 3. Add FK columns to Users table
    op.add_column('users', sa.Column('role_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('roles.id', ondelete='SET NULL'), nullable=True))
    op.add_column('users', sa.Column('organization_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True))
    op.create_index('ix_users_role_id', 'users', ['role_id'])
    op.create_index('ix_users_organization_id', 'users', ['organization_id'])

    # 4. Create Audience table
    op.create_table(
        'audiences',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('full_name', sa.String(255), nullable=False),
        sa.Column('email', sa.String(255), nullable=True),
        sa.Column('phone_number', sa.String(50), nullable=True),
        sa.Column('gender', sa.String(50), nullable=True),
        sa.Column('date_of_birth', sa.Date(), nullable=True),
        sa.Column('occupation', sa.String(255), nullable=True),
        sa.Column('country', sa.String(100), nullable=True),
        sa.Column('state', sa.String(100), nullable=True),
        sa.Column('district', sa.String(100), nullable=True),
        sa.Column('city', sa.String(100), nullable=True),
        sa.Column('preferred_language', sa.String(50), nullable=True, server_default='en'),
        sa.Column('organization_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True),
        sa.Column('department', sa.String(255), nullable=True),
        sa.Column('engagement_score', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False)
    )
    op.create_index('ix_audiences_full_name', 'audiences', ['full_name'])
    op.create_index('ix_audiences_email', 'audiences', ['email'])
    op.create_index('ix_audiences_phone_number', 'audiences', ['phone_number'])
    op.create_index('ix_audiences_country', 'audiences', ['country'])
    op.create_index('ix_audiences_state', 'audiences', ['state'])
    op.create_index('ix_audiences_district', 'audiences', ['district'])
    op.create_index('ix_audiences_city', 'audiences', ['city'])
    op.create_index('ix_audiences_preferred_language', 'audiences', ['preferred_language'])
    op.create_index('ix_audiences_organization_id', 'audiences', ['organization_id'])
    op.create_index('ix_audiences_engagement_score', 'audiences', ['engagement_score'])

    # 5. Create Audience Segments table
    op.create_table(
        'audience_segments',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('criteria', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('organization_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=True),
        sa.Column('created_by_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False)
    )
    op.create_index('ix_audience_segments_name', 'audience_segments', ['name'])
    op.create_index('ix_audience_segments_organization_id', 'audience_segments', ['organization_id'])
    op.create_index('ix_audience_segments_created_by_id', 'audience_segments', ['created_by_id'])

    # 6. Create Segment Audiences junction table
    op.create_table(
        'segment_audiences',
        sa.Column('segment_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('audience_segments.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('audience_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('audiences.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False)
    )

    # 7. Create Templates table
    op.create_table(
        'templates',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('category', sa.String(100), nullable=True),
        sa.Column('channel', sa.String(50), nullable=True),
        sa.Column('source_language', sa.String(10), nullable=False, server_default='en'),
        sa.Column('body_content', sa.Text(), nullable=False),
        sa.Column('variables', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.Column('organization_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True),
        sa.Column('created_by_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False)
    )
    op.create_index('ix_templates_name', 'templates', ['name'])
    op.create_index('ix_templates_category', 'templates', ['category'])
    op.create_index('ix_templates_channel', 'templates', ['channel'])
    op.create_index('ix_templates_organization_id', 'templates', ['organization_id'])
    op.create_index('ix_templates_created_by_id', 'templates', ['created_by_id'])

    # 8. Update Campaigns table for name, campaign_type, organization_id, template_id
    op.add_column('campaigns', sa.Column('name', sa.String(255), nullable=True))
    op.execute("UPDATE campaigns SET name = title WHERE name IS NULL AND title IS NOT NULL")
    op.execute("UPDATE campaigns SET name = 'Default Campaign' WHERE name IS NULL")
    op.alter_column('campaigns', 'name', nullable=False)

    op.add_column('campaigns', sa.Column('campaign_type', sa.String(100), nullable=False, server_default='BROADCAST'))
    op.add_column('campaigns', sa.Column('organization_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True))
    op.add_column('campaigns', sa.Column('template_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('templates.id', ondelete='SET NULL'), nullable=True))

    op.create_index('ix_campaigns_name', 'campaigns', ['name'])
    op.create_index('ix_campaigns_status', 'campaigns', ['status'])
    op.create_index('ix_campaigns_organization_id', 'campaigns', ['organization_id'])
    op.create_index('ix_campaigns_template_id', 'campaigns', ['template_id'])
    op.create_index('ix_campaigns_created_by_id', 'campaigns', ['created_by_id'])
    op.create_index('ix_campaigns_scheduled_at', 'campaigns', ['scheduled_at'])

    # 9. Create Campaign Segments junction table
    op.create_table(
        'campaign_segments',
        sa.Column('campaign_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('campaigns.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('segment_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('audience_segments.id', ondelete='CASCADE'), primary_key=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False)
    )

def downgrade() -> None:
    op.drop_table('campaign_segments')
    op.drop_constraint('fk_campaigns_template_id', 'campaigns', type_='foreignkey')
    op.drop_constraint('fk_campaigns_organization_id', 'campaigns', type_='foreignkey')
    op.drop_column('campaigns', 'template_id')
    op.drop_column('campaigns', 'organization_id')
    op.drop_column('campaigns', 'campaign_type')
    op.drop_column('campaigns', 'name')
    
    op.drop_table('templates')
    op.drop_table('segment_audiences')
    op.drop_table('audience_segments')
    op.drop_table('audiences')

    op.drop_column('users', 'organization_id')
    op.drop_column('users', 'role_id')
    op.drop_table('roles')
    op.drop_table('organizations')
