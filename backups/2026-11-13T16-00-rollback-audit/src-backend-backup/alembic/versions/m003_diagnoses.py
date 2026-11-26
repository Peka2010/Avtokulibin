"""
M003: Diagnoses Table
v14 (Base Tables)
- Create diagnoses table with TEXT status (migrated to ENUM in M011)
- Add diagnosis-related constraints and indexes
- FK to users and cars

Refs:
- 02-Data-Model.md §2.4
"""

from alembic import op
import sqlalchemy as sa

revision = 'm003_diagnoses'
down_revision = 'm002_cars'
branch_labels = ('diagnoses',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: diagnoses table (TEXT status, ENUM in M011)
    # ============================================================
    op.create_table(
        'diagnoses',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('car_id', sa.UUID(), nullable=False),
        sa.Column('query', sa.TEXT(), nullable=False),
        sa.Column('causes', sa.JSONB(), nullable=False, server_default='[]'),
        sa.Column('confidence', sa.FLOAT(), nullable=False, server_default='0.0'),
        sa.Column('needs_stc', sa.BOOLEAN(), nullable=False, server_default='false'),
        sa.Column('parts_needed', sa.BOOLEAN(), nullable=False, server_default='false'),
        sa.Column('is_confirmed', sa.BOOLEAN(), nullable=False, server_default='false'),
        # TEXT status — migrated to diagnosis_status ENUM in M011
        sa.Column('status', sa.TEXT(), nullable=False, server_default='pending'),
        sa.Column('retry_count', sa.INTEGER(), nullable=False, server_default='0'),
        sa.Column('techcard_id', sa.UUID(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
    )

    # Foreign keys
    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT fk_diagnoses_user_id
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
    """)

    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT fk_diagnoses_car_id
        FOREIGN KEY (car_id) REFERENCES cars(id) ON DELETE CASCADE;
    """)

    # ============================================================
    # STEP 2: CHECK constraints
    # ============================================================
    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT chk_diagnoses_query_length
        CHECK (length(query) >= 10 AND length(query) <= 2000);
    """)

    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT chk_diagnoses_confidence_range
        CHECK (confidence BETWEEN 0.0 AND 1.0);
    """)

    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT chk_diagnoses_retry_count
        CHECK (retry_count >= 0 AND retry_count <= 3);
    """)

    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT chk_diagnoses_is_confirmed
        CHECK (is_confirmed IN (TRUE, FALSE));
    """)

    op.execute("""
        ALTER TABLE diagnoses
        ADD CONSTRAINT chk_diagnoses_status_values
        CHECK (status IN ('pending', 'analyzing', 'complete', 'confirmed', 'clarified', 'failed', 'archived'));
    """)

    # ============================================================
    # STEP 3: Indexes
    # ============================================================
    op.create_index('idx_diagnoses_user_id', 'diagnoses', ['user_id'])
    op.create_index('idx_diagnoses_car_id', 'diagnoses', ['car_id'])
    op.create_index('idx_diagnoses_status', 'diagnoses', ['status'],
                    postgresql_where=sa.text("status != 'archived'"))
    op.create_index('idx_diagnoses_created_at', 'diagnoses', ['created_at DESC'])

    # ============================================================
    # STEP 4: Triggers
    # ============================================================
    op.execute("""
        CREATE TRIGGER trg_diagnoses_updated_at
            BEFORE UPDATE ON diagnoses
            FOR EACH ROW
            EXECUTE FUNCTION update_updated_at_column();
    """)

    # ============================================================
    # STEP 5: Comments
    # ============================================================
    op.execute("""
        COMMENT ON TABLE diagnoses IS 'Результаты AI-диагностики';
        COMMENT ON COLUMN diagnoses.causes IS 'JSON array: [{"description": "...", "probability": 0.5, "recommended_action": "..."}]';
        COMMENT ON COLUMN diagnoses.is_confirmed IS 'Подтверждена ли диагностика пользователем (для state machine)';
        COMMENT ON COLUMN diagnoses.status IS 'Статус lifecycle: pending→analyzing→complete→{confirmed|clarified|failed|archived}';
        COMMENT ON COLUMN diagnoses.retry_count IS 'Количество retry AI-запроса (max 3)';
        COMMENT ON COLUMN diagnoses.updated_at IS 'Обновляется при каждом изменении status или is_confirmed';
    """)


def downgrade() -> None:
    # Drop triggers
    op.execute("DROP TRIGGER IF EXISTS trg_diagnoses_updated_at ON diagnoses")

    # Drop indexes
    op.execute("DROP INDEX IF EXISTS idx_diagnoses_created_at")
    op.execute("DROP INDEX IF EXISTS idx_diagnoses_status")
    op.execute("DROP INDEX IF EXISTS idx_diagnoses_car_id")
    op.execute("DROP INDEX IF EXISTS idx_diagnoses_user_id")

    # Drop constraints
    op.execute("DROP CONSTRAINT IF EXISTS chk_diagnoses_status_values ON diagnoses")
    op.execute("DROP CONSTRAINT IF EXISTS chk_diagnoses_is_confirmed ON diagnoses")
    op.execute("DROP CONSTRAINT IF EXISTS chk_diagnoses_retry_count ON diagnoses")
    op.execute("DROP CONSTRAINT IF EXISTS chk_diagnoses_confidence_range ON diagnoses")
    op.execute("DROP CONSTRAINT IF EXISTS chk_diagnoses_query_length ON diagnoses")
    op.execute("DROP CONSTRAINT IF EXISTS fk_diagnoses_car_id ON diagnoses")
    op.execute("DROP CONSTRAINT IF EXISTS fk_diagnoses_user_id ON diagnoses")

    # Drop table
    op.drop_table('diagnoses')
