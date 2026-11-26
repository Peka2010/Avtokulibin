"""M020: KB Entry Review Workflow

Add moderation workflow columns to kb_entries table.

Changes:
  - Added columns: reviewed_by (UUID), reviewed_at (TIMESTAMPTZ), review_comment (TEXT)
  - State machine: draft → reviewing → {published | rejected} → archived

References:
  - 02-Data-Model.md §2.6 (KnowledgeBase entity)
  - GAP-FIX-PLAN-v1.0.md G-18 (KB approval workflow)
"""

from alembic import op
import sqlalchemy as sa

revision = 'm020_kb_review_workflow'
down_revision = 'm019_service_prices'
branch_labels = ('kb_review_workflow',)
depends_on = None


def upgrade() -> None:
    # Add moderation columns
    op.add_column('kb_entries', sa.Column('reviewed_by', sa.UUID(), nullable=True))
    op.add_column('kb_entries', sa.Column('reviewed_at', sa.TIMESTAMP(timezone=True), nullable=True))
    op.add_column('kb_entries', sa.Column('review_comment', sa.TEXT(), nullable=True))

    # Add FK constraint (optional — references users table)
    op.create_foreign_key(
        'fk_kb_entries_reviewed_by_user',
        'kb_entries', 'users',
        ['reviewed_by'], ['id'],
        ondelete='SET NULL'
    )

    # Add index for filtering by status (reviewing, rejected)
    op.create_index(
        'idx_kb_entries_review_status',
        'kb_entries',
        ['status'],
        postgresql_where=sa.text("status IN ('reviewing', 'rejected')")
    )


def downgrade() -> None:
    op.drop_index('idx_kb_entries_review_status', table_name='kb_entries')
    op.drop_constraint('fk_kb_entries_reviewed_by_user', 'kb_entries', type_='foreignkey')
    op.drop_column('kb_entries', 'review_comment')
    op.drop_column('kb_entries', 'reviewed_at')
    op.drop_column('kb_entries', 'reviewed_by')
