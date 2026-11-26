"""
M011: Diagnosis State Enforcement Migration
v14 (CF-13, CF-25)
- Create diagnosis_status ENUM type
- Alter diagnoses.status from TEXT CHECK to diagnosis_status ENUM
- Add techcard_id FK to diagnoses
- Add argon2id flexible CHECK on users.password_hash
- Add idx_diagnoses_user_status composite index
- Add idx_diagnoses_techcard partial index
- Add chk_diagnosis_status_is_confirmed constraint
- Add is_locked/is_suspended columns to users

Refs:
- CF-13: Diagnosis State Machine DB Enforcement
- CF-25: Argon2id flexible CHECK constraint
- 02-Data-Model.md §2.4
- 03-State-Machines.md §2
"""

from alembic import op
import sqlalchemy as sa

revision = 'm011_diagnosis_state_enforcement'
down_revision = 'm010_all_constraints'
branch_labels = ('migrations',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # PART 1: Diagnosis State Machine (CF-13)
    # ============================================================

    # Step 1: Create diagnosis_status ENUM type
    op.execute("""
        CREATE TYPE diagnosis_status AS ENUM (
            'pending', 'analyzing', 'complete', 'confirmed',
            'clarified', 'failed', 'archived'
        );
    """)

    # Step 2: Add techcard_id FK column first (before altering status)
    op.add_column('diagnoses', sa.Column('techcard_id', sa.UUID(), nullable=True))

    # Step 3: Create foreign key to techcards
    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT fk_diagnoses_techcard
        FOREIGN KEY (techcard_id) REFERENCES techcards(id);
    """)

    # Step 4: Create temporary column, migrate, swap
    op.execute("""
        ALTER TABLE diagnoses
        ADD COLUMN status_new diagnosis_status;
    """)

    # Migrate existing status values
    op.execute("""
        UPDATE diagnoses SET status_new = status::diagnosis_status
        WHERE status IN ('pending', 'analyzing', 'complete', 'confirmed', 'clarified', 'failed', 'archived');
    """)

    # Default for any NULL or invalid values
    op.execute("""
        UPDATE diagnoses SET status_new = 'pending'
        WHERE status_new IS NULL;
    """)

    # Step 5: Drop old, rename new
    op.execute("ALTER TABLE diagnoses DROP COLUMN status")
    op.execute("ALTER TABLE diagnoses RENAME COLUMN status_new TO status")

    # Step 6: Set defaults and constraints
    op.execute("ALTER TABLE diagnoses ALTER COLUMN status SET DEFAULT 'pending'")
    op.execute("ALTER TABLE diagnoses ALTER COLUMN status SET NOT NULL")

    # Step 7: Add is_confirmed constraint (must align with status)
    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT chk_diagnosis_status_is_confirmed
        CHECK (
            (status = 'confirmed' AND is_confirmed = TRUE) OR
            (status != 'confirmed' AND is_confirmed = FALSE)
        );
    """)

    # Step 8: Add composite indexes
    op.execute("""
        CREATE INDEX idx_diagnoses_user_status
        ON diagnoses(user_id, status, created_at DESC);
    """)

    op.execute("""
        CREATE INDEX idx_diagnoses_techcard
        ON diagnoses(techcard_id) WHERE techcard_id IS NOT NULL;
    """)

    # Step 9: Add is_locked/is_suspended columns to users (v14 Blocking Fix #1)
    op.add_column('users', sa.Column('is_locked', sa.BOOLEAN(), nullable=False, server_default='false'))
    op.add_column('users', sa.Column('locked_until', sa.TIMESTAMP(with_timezone=True), nullable=True))
    op.add_column('users', sa.Column('is_suspended', sa.BOOLEAN(), nullable=False, server_default='false'))
    op.add_column('users', sa.Column('suspended_reason', sa.TEXT(), nullable=True))

    # Step 10: Add comments
    op.execute("""
        COMMENT ON TYPE diagnosis_status IS 'Diagnosis lifecycle statuses';
        COMMENT ON COLUMN diagnoses.techcard_id IS 'FK to created techcard after diagnosis confirmed (auto-populated by trigger)';
        COMMENT ON COLUMN diagnoses.status IS 'Lifecycle: pending→analyzing→complete→{confirmed|clarified|failed|archived}';
    """)

    # ============================================================
    # PART 2: Argon2id Flexible CHECK (CF-25)
    # ============================================================

    # Replace rigid CHECK with flexible LIKE pattern
    # This allows argon2id parameter changes without DDL
    op.execute("""
        ALTER TABLE users
        DROP CONSTRAINT IF EXISTS users_password_hash_check;
    """)

    op.execute("""
        ALTER TABLE users
        ADD CONSTRAINT chk_users_password_hash
        CHECK (password_hash IS NULL OR password_hash LIKE '$argon2id$%');
    """)


def downgrade() -> None:
    # ============================================================
    # PART 1: Reverse Diagnosis State Machine
    # ============================================================

    # Drop constraints and indexes
    op.execute("DROP CONSTRAINT IF EXISTS chk_diagnosis_status_is_confirmed ON diagnoses")
    op.execute("DROP CONSTRAINT IF EXISTS fk_diagnoses_techcard ON diagnoses")
    op.drop_index('idx_diagnoses_user_status')
    op.drop_index('idx_diagnoses_techcard')

    # Remove techcard_id FK column
    op.drop_column('diagnoses', 'techcard_id')

    # Revert ENUM to TEXT
    op.execute("""
        ALTER TABLE diagnoses
        ADD COLUMN status_old TEXT;
    """)
    op.execute("""
        UPDATE diagnoses SET status_old = status::text;
    """)
    op.execute("ALTER TABLE diagnoses DROP COLUMN status")
    op.execute("ALTER TABLE diagnoses RENAME COLUMN status_old TO status")
    op.execute("DROP TYPE IF EXISTS diagnosis_status")

    # ============================================================
    # PART 2: Reverse Argon2id Flexible CHECK
    # ============================================================

    op.execute("""
        ALTER TABLE users
        DROP CONSTRAINT IF EXISTS chk_users_password_hash;
    """)

    # Reverse is_locked/is_suspended columns
    op.drop_column('users', 'suspended_reason')
    op.drop_column('users', 'is_suspended')
    op.drop_column('users', 'locked_until')
    op.drop_column('users', 'is_locked')
