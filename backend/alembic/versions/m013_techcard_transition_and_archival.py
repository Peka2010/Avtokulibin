"""
M013: TechCard Transition Validation + Archival Flow Fix
v14 (Sprint 2.2 P1)
- Create validate_techcard_transition() trigger (2.2-10)
- Fix is_confirmed archival flow: reset to FALSE before confirmed → archived (2.2-16)
- Create idx_techcards_status partial index (already in M004, add if missing)

Refs:
- ARCH-STATE-007: TechCard transition validation
- ARCH-STATE-004: is_confirmed archival flow
"""

from alembic import op
import sqlalchemy as sa

revision = 'm013_techcard_transition_and_archival'
down_revision = 'm012_techcard_enum'
branch_labels = ('sprint_2_2',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: TechCard transition validation trigger (ARCH-STATE-007)
    # ============================================================
    # Ensures valid TechCard lifecycle transitions:
    # pending → generating → ready → {downloaded | expired} → archived
    # pending → generating → failed (or back to pending for retry)
    op.execute("""
        CREATE OR REPLACE FUNCTION validate_techcard_transition()
        RETURNS TRIGGER AS $$
        BEGIN
            -- pending → generating OR failed (retry)
            IF OLD.status = 'pending' AND NEW.status NOT IN ('generating', 'failed') THEN
                RAISE EXCEPTION 'Invalid TechCard transition: pending -> %', NEW.status;
            END IF;

            -- generating → ready OR failed
            IF OLD.status = 'generating' AND NEW.status NOT IN ('ready', 'failed') THEN
                RAISE EXCEPTION 'Invalid TechCard transition: generating -> %', NEW.status;
            END IF;

            -- ready → downloaded OR expired OR archived
            IF OLD.status = 'ready' AND NEW.status NOT IN ('downloaded', 'expired', 'archived') THEN
                RAISE EXCEPTION 'Invalid TechCard transition: ready -> %', NEW.status;
            END IF;

            -- failed → pending (retry generation)
            IF OLD.status = 'failed' AND NEW.status NOT IN ('pending') THEN
                RAISE EXCEPTION 'Invalid TechCard transition: failed -> %', NEW.status;
            END IF;

            -- downloaded → archived (only archival)
            IF OLD.status = 'downloaded' AND NEW.status != 'archived' THEN
                RAISE EXCEPTION 'Invalid TechCard transition: downloaded -> %', NEW.status;
            END IF;

            -- expired → archived (only archival)
            IF OLD.status = 'expired' AND NEW.status != 'archived' THEN
                RAISE EXCEPTION 'Invalid TechCard transition: expired -> %', NEW.status;
            END IF;

            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE OR REPLACE TRIGGER trg_techcard_transition
            BEFORE UPDATE ON techcards
            FOR EACH ROW
            WHEN (OLD.status IS DISTINCT FROM NEW.status)
            EXECUTE FUNCTION validate_techcard_transition();
    """)

    # ============================================================
    # STEP 2: Fix is_confirmed archival flow (ARCH-STATE-004)
    # Reset is_confirmed to FALSE before confirmed → archived transition
    # This ensures the archived diagnosis doesn't carry stale confirmation state.
    # ============================================================
    op.execute("""
        CREATE OR REPLACE FUNCTION reset_is_confirmed_on_archive()
        RETURNS TRIGGER AS $$
        BEGIN
            -- When transitioning to archived, reset is_confirmed to FALSE
            -- This prevents stale confirmation state in archived records
            IF NEW.status = 'archived' AND OLD.status = 'confirmed' THEN
                NEW.is_confirmed := FALSE;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE OR REPLACE TRIGGER trg_reset_is_confirmed_on_archive
            BEFORE UPDATE ON diagnoses
            FOR EACH ROW
            WHEN (OLD.status IS DISTINCT FROM NEW.status AND NEW.status = 'archived')
            EXECUTE FUNCTION reset_is_confirmed_on_archive();
    """)

    # ============================================================
    # STEP 3: Comments
    # ============================================================
    op.execute("""
        COMMENT ON FUNCTION validate_techcard_transition()
        IS 'Enforces valid TechCard lifecycle transitions: pending→generating→{ready|failed}→{downloaded|expired}→archived';
    """)

    op.execute("""
        COMMENT ON FUNCTION reset_is_confirmed_on_archive()
        IS 'Resets is_confirmed to FALSE when diagnosis transitions from confirmed to archived (ARCH-STATE-004 fix)';
    """)


def downgrade() -> None:
    # Drop triggers and functions
    op.execute("DROP TRIGGER IF EXISTS trg_reset_is_confirmed_on_archive ON diagnoses")
    op.execute("DROP FUNCTION IF EXISTS reset_is_confirmed_on_archive()")
    op.execute("DROP TRIGGER IF EXISTS trg_techcard_transition ON techcards")
    op.execute("DROP FUNCTION IF EXISTS validate_techcard_transition()")
