"""
M010: CHECK Constraints + Final Comments
v14 (Constraints Finalization)
- Add remaining CHECK constraints not covered in table migrations
- Add final COMMENT statements for documentation
- Prepare for M011 (diagnosis ENUM migration) and M012 (techcard ENUM migration)

Refs:
- 02-Data-Model.md (all sections)
- CF-25: Argon2id flexible CHECK (applied in M011)
"""

from alembic import op
import sqlalchemy as sa

revision = 'm010_all_constraints'
down_revision = 'm009_all_triggers'
branch_labels = ('constraints',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: Users additional constraints
    # ============================================================

    # Ensure is_locked and locked_until are consistent
    op.execute("""
        ALTER TABLE users
        ADD CONSTRAINT chk_users_lock_consistency
        CHECK (
            (is_locked = FALSE AND locked_until IS NULL) OR
            (is_locked = TRUE AND locked_until IS NOT NULL)
        );
    """)

    # Ensure has_password and password_hash are consistent
    op.execute("""
        ALTER TABLE users
        ADD CONSTRAINT chk_users_password_consistency
        CHECK (
            (has_password = TRUE AND password_hash IS NOT NULL) OR
            (has_password = FALSE AND password_hash IS NULL)
        );
    """)

    # ============================================================
    # STEP 2: TechCards additional constraints
    # ============================================================

    # docx_url_expires_at should be > created_at if set
    op.execute("""
        ALTER TABLE techcards
        ADD CONSTRAINT chk_techcards_docx_ttl
        CHECK (docx_url_expires_at IS NULL OR docx_url_expires_at > created_at);
    """)

    # ============================================================
    # STEP 3: Payments additional constraints
    # ============================================================

    # paid_at should be > created_at if set
    op.execute("""
        ALTER TABLE payments
        ADD CONSTRAINT chk_payments_paid_at
        CHECK (paid_at IS NULL OR paid_at > created_at);
    """)

    # paid_at should only be set if status is 'paid'
    op.execute("""
        ALTER TABLE payments
        ADD CONSTRAINT chk_payments_paid_at_status
        CHECK (
            (status = 'paid' AND paid_at IS NOT NULL) OR
            (status != 'paid' AND paid_at IS NULL)
        );
    """)

    # ============================================================
    # STEP 4: Final comments
    # ============================================================

    op.execute("""
        COMMENT ON CONSTRAINT chk_users_lock_consistency ON users
        IS 'is_locked and locked_until must be consistent';
    """)

    op.execute("""
        COMMENT ON CONSTRAINT chk_users_password_consistency ON users
        IS 'has_password and password_hash must be consistent';
    """)

    op.execute("""
        COMMENT ON CONSTRAINT chk_techcards_docx_ttl ON techcards
        IS 'docx_url_expires_at must be after created_at';
    """)

    op.execute("""
        COMMENT ON CONSTRAINT chk_payments_paid_at ON payments
        IS 'paid_at must be after created_at';
    """)

    op.execute("""
        COMMENT ON CONSTRAINT chk_payments_paid_at_status ON payments
        IS 'paid_at must be set only when status = paid';
    """)


def downgrade() -> None:
    # Drop all constraints added in this migration
    op.execute("DROP CONSTRAINT IF EXISTS chk_payments_paid_at_status ON payments")
    op.execute("DROP CONSTRAINT IF EXISTS chk_payments_paid_at ON payments")
    op.execute("DROP CONSTRAINT IF EXISTS chk_techcards_docx_ttl ON techcards")
    op.execute("DROP CONSTRAINT IF EXISTS chk_users_password_consistency ON users")
    op.execute("DROP CONSTRAINT IF EXISTS chk_users_lock_consistency ON users")
