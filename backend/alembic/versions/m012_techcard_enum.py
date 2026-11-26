"""
M012: TechCard ENUM Migration
v14 (CF-15, CF-26)
- Create techcard_status ENUM type
- Alter techcards.status from TEXT CHECK to techcard_status ENUM
- Add docx_url_expires_at and download_count columns
- Create idx_techcards_status partial index

Refs:
- CF-15: TechCard State Separation
- CF-26: TechCard ENUM type
- 02-Data-Model.md §2.5
- 03-State-Machines.md §4
"""

from alembic import op
import sqlalchemy as sa

revision = 'm012_techcard_enum'
down_revision = 'm011_diagnosis_state_enforcement'
branch_labels = ('migrations',)
depends_on = 'm011_diagnosis_state_enforcement'


def upgrade() -> None:
    # Step 1: Create techcard_status ENUM type
    op.execute("CREATE TYPE techcard_status AS ENUM ('pending', 'generating', 'ready', 'failed', 'expired', 'downloaded', 'archived')")

    # Step 2: Add new columns first (to avoid ALTERing the status column in-place)
    op.add_column('techcards', sa.Column('docx_url_expires_at', sa.TIMESTAMP(with_timezone=True), nullable=True))
    op.add_column('techcards', sa.Column('download_count', sa.Integer(), nullable=False, server_default='0'))

    # Step 3: Create a temporary TEXT column, migrate data, then swap
    op.execute("""
        ALTER TABLE techcards
        ADD COLUMN status_new techcard_status;
    """)

    # Migrate existing status values — include 'pending' (CF-15)
    op.execute("""
        UPDATE techcards SET status_new = status::techcard_status
        WHERE status IN ('pending', 'generating', 'ready', 'failed', 'expired', 'downloaded', 'archived');
    """)

    # For any NULL or invalid values, set default 'pending'
    op.execute("""
        UPDATE techcards SET status_new = 'pending'
        WHERE status_new IS NULL;
    """)

    # Step 4: Drop old column, rename new
    op.execute("ALTER TABLE techcards DROP COLUMN status")
    op.execute("ALTER TABLE techcards RENAME COLUMN status_new TO status")

    # Step 5: Set default and NOT NULL constraint
    op.execute("ALTER TABLE techcards ALTER COLUMN status SET DEFAULT 'pending'")
    op.execute("ALTER TABLE techcards ALTER COLUMN status SET NOT NULL")

    # Step 6: Create idx_techcards_status partial index
    op.execute("""
        CREATE INDEX idx_techcards_status ON techcards(status)
        WHERE status IN ('ready', 'generating', 'pending');
    """)

    # Step 7: Update index names
    op.execute("DROP INDEX IF EXISTS idx_techcards_status_old")

    # Step 8: Add comments
    op.execute("""
        COMMENT ON TYPE techcard_status IS 'TechCard lifecycle statuses';
        COMMENT ON COLUMN techcards.docx_url_expires_at IS 'TTL 7 days from generation: docx_url becomes invalid after this date';
        COMMENT ON COLUMN techcards.download_count IS 'Download counter for analytics (D2.3)';
        COMMENT ON COLUMN techcards.status IS 'Lifecycle: pending→generating→{ready|failed}→{downloaded|expired}→archived';
    """)


def downgrade() -> None:
    # Revert ENUM to TEXT
    op.execute("ALTER TABLE techcards ADD COLUMN status_old TEXT")
    op.execute("ALTER TABLE techcards UPDATE status_old = status::text")
    op.execute("ALTER TABLE techcards DROP COLUMN status")
    op.execute("ALTER TABLE techcards RENAME COLUMN status_old TO status")
    op.execute("DROP TYPE IF EXISTS techcard_status")

    # Remove new columns
    op.drop_column('techcards', 'docx_url_expires_at')
    op.drop_column('techcards', 'download_count')

    # Drop new indexes
    op.execute("DROP INDEX IF EXISTS idx_techcards_status")
