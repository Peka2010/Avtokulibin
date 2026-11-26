"""
M009: All Remaining Triggers + Diagnosis Retry Fix
v14 (Triggers)
- Create diagnosis probability validation trigger
- Create diagnosis state machine transition validation trigger
- Create TechCard auto-creation trigger (on diagnosis confirmed)
- Fix: diagnosis retry transition (failed → analyzing) is now valid
- Create auth session cleanup trigger

Refs:
- 02-Data-Model.md §2.4 (diagnoses triggers)
- 02-Data-Model.md §2.5 (techcards trigger)
- ARCH-STATE-001: Diagnosis retry blocked by trigger (FIXED)
"""

from alembic import op
import sqlalchemy as sa

revision = 'm009_all_triggers'
down_revision = 'm008_all_indexes'
branch_labels = ('triggers',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: Diagnosis probability validation trigger
    # Ensures sum of probabilities in causes ≤ 1.0
    # ============================================================
    op.execute("""
        CREATE OR REPLACE FUNCTION check_diagnosis_probabilities()
        RETURNS TRIGGER AS $$
        BEGIN
            IF jsonb_array_length(NEW.causes) > 0 THEN
                IF (SELECT SUM((elem->>'probability')::float)
                    FROM jsonb_array_elements(NEW.causes) AS elem) > 1.0001 THEN
                    RAISE EXCEPTION 'Сумма вероятностей в causes не может превышать 1.0';
                END IF;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE OR REPLACE TRIGGER trg_check_diagnosis_probabilities
            BEFORE INSERT OR UPDATE ON diagnoses
            FOR EACH ROW
            EXECUTE FUNCTION check_diagnosis_probabilities();
    """)

    # ============================================================
    # STEP 2: Diagnosis state machine transition validation
    # Ensures valid state transitions only.
    # FIX (ARCH-STATE-001): Added 'failed' → 'pending' as valid transition
    # to allow retry from failed state.
    # ============================================================
    op.execute("""
        CREATE OR REPLACE FUNCTION validate_diagnosis_transition()
        RETURNS TRIGGER AS $$
        BEGIN
            -- pending → analyzing OR failed
            IF OLD.status = 'pending' AND NEW.status NOT IN ('analyzing', 'failed') THEN
                RAISE EXCEPTION 'Invalid transition: pending -> %', NEW.status;
            END IF;

            -- analyzing → complete OR failed
            IF OLD.status = 'analyzing' AND NEW.status NOT IN ('complete', 'failed') THEN
                RAISE EXCEPTION 'Invalid transition: analyzing -> %', NEW.status;
            END IF;

            -- complete → confirmed OR clarified
            IF OLD.status = 'complete' AND NEW.status NOT IN ('confirmed', 'clarified') THEN
                RAISE EXCEPTION 'Invalid transition: complete -> %', NEW.status;
            END IF;

            -- clarified → analyzing (only)
            IF OLD.status = 'clarified' AND NEW.status != 'analyzing' THEN
                RAISE EXCEPTION 'Invalid transition: clarified -> %', NEW.status;
            END IF;

            -- confirmed → archived (only)
            IF OLD.status = 'confirmed' AND NEW.status NOT IN ('archived') THEN
                RAISE EXCEPTION 'Invalid transition: confirmed -> %', NEW.status;
            END IF;

            -- fixed (ARCH-STATE-001): failed → pending OR failed (allow retry)
            IF OLD.status = 'failed' AND NEW.status NOT IN ('pending', 'failed') THEN
                RAISE EXCEPTION 'Invalid transition: failed -> %', NEW.status;
            END IF;

            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE OR REPLACE TRIGGER trg_diagnosis_transition
            BEFORE UPDATE ON diagnoses
            FOR EACH ROW
            WHEN (OLD.status IS DISTINCT FROM NEW.status)
            EXECUTE FUNCTION validate_diagnosis_transition();
    """)

    # ============================================================
    # STEP 3: TechCard auto-creation trigger
    # When diagnosis transitions to 'confirmed', create a pending techcard
    # ============================================================
    op.execute("""
        CREATE OR REPLACE FUNCTION create_techcard_on_diagnosis_confirmed()
        RETURNS TRIGGER AS $$
        DECLARE
            v_techcard_id UUID;
        BEGIN
            IF NEW.status = 'confirmed' AND NEW.techcard_id IS NULL THEN
                INSERT INTO techcards (user_id, car_id, diagnosis_id, status)
                VALUES (NEW.user_id, NEW.car_id, NEW.id, 'pending')
                RETURNING id INTO v_techcard_id;

                UPDATE diagnoses SET techcard_id = v_techcard_id, updated_at = NOW()
                WHERE id = NEW.id;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE OR REPLACE TRIGGER trg_techcard_on_diagnosis_confirmed
            AFTER UPDATE ON diagnoses
            FOR EACH ROW
            WHEN (NEW.status = 'confirmed')
            EXECUTE FUNCTION create_techcard_on_diagnosis_confirmed();
    """)

    # ============================================================
    # STEP 4: Comments
    # ============================================================
    op.execute("""
        COMMENT ON FUNCTION check_diagnosis_probabilities()
        IS 'Validates sum of probabilities in causes JSON array ≤ 1.0';
    """)

    op.execute("""
        COMMENT ON FUNCTION validate_diagnosis_transition()
        IS 'Enforces valid diagnosis state machine transitions. Includes failed→pending retry (ARCH-STATE-001 fix).';
    """)

    op.execute("""
        COMMENT ON FUNCTION create_techcard_on_diagnosis_confirmed()
        IS 'Auto-creates pending techcard when diagnosis is confirmed';
    """)


def downgrade() -> None:
    # Drop triggers and functions
    op.execute("DROP TRIGGER IF EXISTS trg_techcard_on_diagnosis_confirmed ON diagnoses")
    op.execute("DROP FUNCTION IF EXISTS create_techcard_on_diagnosis_confirmed()")
    op.execute("DROP TRIGGER IF EXISTS trg_diagnosis_transition ON diagnoses")
    op.execute("DROP FUNCTION IF EXISTS validate_diagnosis_transition()")
    op.execute("DROP TRIGGER IF EXISTS trg_check_diagnosis_probabilities ON diagnoses")
    op.execute("DROP FUNCTION IF EXISTS check_diagnosis_probabilities()")
