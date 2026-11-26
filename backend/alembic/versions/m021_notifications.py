"""M021: Notifications System

Create notifications table with delivery tracking.

Schema:
  notifications (
    id          UUID PK
    user_id     UUID FK→users.id
    type        VARCHAR   (system, diagnosis, collection, part, promo)
    title       VARCHAR(200)
    body        TEXT
    read        BOOLEAN   DEFAULT false
    scheduled_at TIMESTAMPTZ (nullable)
    sent_at     TIMESTAMPTZ (nullable)
    created_at  TIMESTAMPTZ DEFAULT NOW()
    updated_at  TIMESTAMPTZ DEFAULT NOW()
  )

State machine:
  pending → sent | failed | cancelled

References:
  - specs/data-model/02-Data-Model.md (Notification entity)
  - specs/data-model/04-Integration-Specs.md (Notification integration)
  - GAP-FIX-PLAN-v1.0.md G-11 (Notification system)
"""

from alembic import op
import sqlalchemy as sa

revision = 'm021_notifications'
down_revision = 'm020_kb_review_workflow'
branch_labels = ('notifications',)
depends_on = None


def upgrade() -> None:
    # Create notifications table
    op.create_table(
        'notifications',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('type', sa.String(50), nullable=False, server_default='system'),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('read', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('scheduled_at', sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column('sent_at', sa.TIMESTAMP(timezone=True), nullable=True),
        sa.Column('status', sa.String(20), nullable=False, server_default='pending'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('NOW()')),
    )

    # Foreign key to users
    op.create_foreign_key(
        'fk_notifications_user_id_user',
        'notifications', 'users',
        ['user_id'], ['id'],
        ondelete='CASCADE'
    )

    # Indexes
    op.create_index('idx_notifications_user_id', 'notifications', ['user_id'])
    op.create_index('idx_notifications_user_read', 'notifications', ['user_id', 'read'])
    op.create_index('idx_notifications_status', 'notifications', ['status'])
    op.create_index('idx_notifications_scheduled', 'notifications', ['scheduled_at'],
                     postgresql_where=sa.text("status = 'pending' AND scheduled_at IS NOT NULL"))


def downgrade() -> None:
    op.drop_index('idx_notifications_scheduled', table_name='notifications')
    op.drop_index('idx_notifications_status', table_name='notifications')
    op.drop_index('idx_notifications_user_read', table_name='notifications')
    op.drop_index('idx_notifications_user_id', table_name='notifications')
    op.drop_constraint('fk_notifications_user_id_user', 'notifications', type_='foreignkey')
    op.drop_table('notifications')
