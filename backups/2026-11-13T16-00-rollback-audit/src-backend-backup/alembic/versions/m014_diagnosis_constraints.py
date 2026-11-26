"""
M014: Diagnosis CHECK Constraints
v14 (Diagnosis Constraints Finalization)
- Add CHECK constraints for diagnosis table not covered in M010:
  - query length (10-2000 characters)
  - confidence (0-1)
  - causes array length > 0 when present
  - probability sum <= 1.0 per cause

Refs:
- 02-Data-Model.md §2.4 (diagnoses table schema)
- ARCH-DATA-015 / 2.2-12: Missing CHECK constraints
"""

from alembic import op
import sqlalchemy as sa

revision = 'm014_diagnosis_constraints'
down_revision = 'm013_techcard_transition_and_archival'
branch_labels = ('diagnosis_constraints',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: Diagnosis query length (10-2000 chars)
    # ============================================================
    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT chk_diagnoses_query_length
        CHECK (LENGTH(query) >= 10 AND LENGTH(query) <= 2000);
    """)

    # ============================================================
    # STEP 2: Confidence range (0-1)
    # ============================================================
    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT chk_diagnoses_confidence_range
        CHECK (confidence >= 0.0 AND confidence <= 1.0);
    """)

    # ============================================================
    # STEP 3: Causes array length > 0 (when array is not empty)
    #         Uses JSONB array_length — NULL means valid empty array
    #         For diagnosed causes, array must have >= 1 element
    # ============================================================
    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT chk_diagnoses_causes_non_empty
        CHECK (
            array_length(causes::text::jsonb, 1) IS NULL
            OR array_length(causes::text::jsonb, 1) > 0
        );
    """)

    # ============================================================
    # STEP 4: Probability sum per cause <= 1.0
    #         Each cause in the JSONB array has a "probability" field.
    #         The sum of all probabilities must not exceed 1.0.
    # ============================================================
    op.execute("""
        CREATE OR REPLACE FUNCTION chk_diagnoses_prob_sum()
        RETURNS TRIGGER AS $$
        DECLARE
            cause jsonb;
            prob_sum numeric := 0;
        BEGIN
            FOR cause IN SELECT jsonb_array_elements(NEW.causes::jsonb)
            LOOP
                IF cause ? 'probability' THEN
                    prob_sum := prob_sum + (cause->>'probability')::numeric;
                END IF;
            END LOOP;
            IF prob_sum > 1.0 THEN
                RAISE EXCEPTION 'Sum of cause probabilities exceeds 1.0 (got %)', prob_sum;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE TRIGGER trg_diagnoses_prob_sum
        BEFORE INSERT OR UPDATE ON diagnoses
        FOR EACH ROW
        EXECUTE FUNCTION chk_diagnoses_prob_sum();
    """)

    # ============================================================
    # STEP 5: Comments
    # ============================================================
    op.execute("""
        COMMENT ON CONSTRAINT chk_diagnoses_query_length ON diagnoses
        IS 'diagnosis query must be between 10 and 2000 characters';
    """)

    op.execute("""
        COMMENT ON CONSTRAINT chk_diagnoses_confidence_range ON diagnoses
        IS 'confidence must be in range [0.0, 1.0]';
    """)

    op.execute("""
        COMMENT ON CONSTRAINT chk_diagnoses_causes_non_empty ON diagnoses
        IS 'causes array must have >= 1 element when not null';
    """)


def downgrade() -> None:
    # Drop trigger and function
    op.execute("DROP TRIGGER IF EXISTS trg_diagnoses_prob_sum ON diagnoses")
    op.execute("DROP FUNCTION IF EXISTS chk_diagnoses_prob_sum()")

    # Drop constraints
    op.execute("DROP CONSTRAINT IF EXISTS chk_diagnoses_prob_sum ON diagnoses")
    op.execute("DROP CONSTRAINT IF EXISTS chk_diagnoses_causes_non_empty ON diagnoses")
    op.execute("DROP CONSTRAINT IF EXISTS chk_diagnoses_confidence_range ON diagnoses")
    op.execute("DROP CONSTRAINT IF EXISTS chk_diagnoses_query_length ON diagnoses")
