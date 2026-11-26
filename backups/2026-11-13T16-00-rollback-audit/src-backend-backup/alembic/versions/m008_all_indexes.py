"""
M008: All Remaining Indexes
v14 (Index Consolidation)
- Create all indexes that were not added in table-specific migrations
- Ensure optimal query performance for all common patterns

Refs:
- 02-Data-Model.md (all sections)
"""

from alembic import op
import sqlalchemy as sa

revision = 'm008_all_indexes'
down_revision = 'm007_payments'
branch_labels = ('indexes',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: Diagnosis additional indexes (from Data Model §2.4)
    # ============================================================
    # Composite index for user diagnosis history by status
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_diagnoses_user_status
        ON diagnoses(user_id, status, created_at DESC);
    """)

    # Partial index for confirmed diagnoses with created_at
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_diagnoses_confirmed
        ON diagnoses(user_id, created_at DESC)
        WHERE is_confirmed = TRUE;
    """)

    # Techcard partial index for active statuses
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_techcards_status_active
        ON techcards(status)
        WHERE status IN ('ready', 'generating', 'pending');
    """)

    # ============================================================
    # STEP 2: Auth sessions additional indexes
    # ============================================================
    # Index for finding all active sessions for a user (used in session cleanup)
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_auth_sessions_user_active
        ON auth_sessions(user_id, status)
        WHERE status = 'active';
    """)

    # ============================================================
    # STEP 3: Cars additional indexes
    # ============================================================
    # Index for user's cars list
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_cars_user_created
        ON cars(user_id, created_at DESC);
    """)

    # ============================================================
    # STEP 4: Payments additional indexes
    # ============================================================
    # Index for user payment history
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_payments_user_created
        ON payments(user_id, created_at DESC);
    """)

    # ============================================================
    # STEP 5: KB entries additional indexes
    # ============================================================
    # Index for published KB entries search
    op.execute("""
        CREATE INDEX IF NOT EXISTS idx_kb_entries_published
        ON kb_entries(make, model, year)
        WHERE status = 'published';
    """)


def downgrade() -> None:
    # Drop all indexes created in this migration
    op.execute("DROP INDEX IF EXISTS idx_kb_entries_published")
    op.execute("DROP INDEX IF EXISTS idx_payments_user_created")
    op.execute("DROP INDEX IF EXISTS idx_cars_user_created")
    op.execute("DROP INDEX IF EXISTS idx_auth_sessions_user_active")
    op.execute("DROP INDEX IF EXISTS idx_techcards_status_active")
    op.execute("DROP INDEX IF EXISTS idx_diagnoses_confirmed")
    op.execute("DROP INDEX IF EXISTS idx_diagnoses_user_status")
