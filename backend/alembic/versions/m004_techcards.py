"""
M004: TechCards and TechCard Parts
v14 (Base Tables)
- Create techcards table with TEXT status (migrated to ENUM in M012)
- Create techcard_parts junction table
- FKs to users, cars, diagnoses

Refs:
- 02-Data-Model.md §2.5
- 02-Data-Model.md §2.6
"""

from alembic import op
import sqlalchemy as sa

revision = 'm004_techcards'
down_revision = 'm003_diagnoses'
branch_labels = ('techcards',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: techcards table (TEXT status, ENUM in M012)
    # ============================================================
    op.create_table(
        'techcards',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('car_id', sa.UUID(), nullable=False),
        sa.Column('diagnosis_id', sa.UUID(), nullable=False),
        sa.Column('docx_url', sa.TEXT(), nullable=False, server_default=''),
        sa.Column('docx_url_expires_at', sa.TIMESTAMP(with_timezone=True), nullable=True),
        sa.Column('status', sa.TEXT(), nullable=False, server_default='pending'),
        sa.Column('download_count', sa.INTEGER(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
    )

    # Foreign keys
    op.execute("""
        ALTER TABLE techcards
        ADD CONSTRAINT fk_techcards_user_id
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
    """)

    op.execute("""
        ALTER TABLE techcards
        ADD CONSTRAINT fk_techcards_car_id
        FOREIGN KEY (car_id) REFERENCES cars(id) ON DELETE CASCADE;
    """)

    op.execute("""
        ALTER TABLE techcards
        ADD CONSTRAINT fk_techcards_diagnosis_id
        FOREIGN KEY (diagnosis_id) REFERENCES diagnoses(id) ON DELETE RESTRICT;
    """)

    # ============================================================
    # STEP 2: CHECK constraints
    # ============================================================
    op.execute("""
        ALTER TABLE techcards
        ADD CONSTRAINT chk_techcards_status_values
        CHECK (status IN ('pending', 'generating', 'ready', 'failed', 'expired', 'downloaded', 'archived'));
    """)

    op.execute("""
        ALTER TABLE techcards
        ADD CONSTRAINT chk_techcards_download_count
        CHECK (download_count >= 0);
    """)

    # ============================================================
    # STEP 3: Triggers
    # ============================================================
    op.execute("""
        CREATE TRIGGER trg_techcards_updated_at
            BEFORE UPDATE ON techcards
            FOR EACH ROW
            EXECUTE FUNCTION update_updated_at_column();
    """)

    # ============================================================
    # STEP 4: techcard_parts junction table
    # ============================================================
    op.create_table(
        'techcard_parts',
        sa.Column('techcard_id', sa.UUID(), nullable=False),
        sa.Column('part_id', sa.UUID(), nullable=False),
        sa.Column('part_name', sa.TEXT(), nullable=False),
        sa.Column('article', sa.TEXT(), nullable=False),
        sa.Column('price', sa.FLOAT(), nullable=False),
        sa.PrimaryKeyConstraint('techcard_id', 'part_id'),
    )

    op.execute("""
        ALTER TABLE techcard_parts
        ADD CONSTRAINT fk_techcard_parts_techcard
        FOREIGN KEY (techcard_id) REFERENCES techcards(id) ON DELETE CASCADE;
    """)

    op.execute("""
        ALTER TABLE techcard_parts
        ADD CONSTRAINT chk_techcard_parts_price
        CHECK (price >= 0);
    """)

    op.create_index('idx_techcard_parts_part_id', 'techcard_parts', ['part_id'])

    # ============================================================
    # STEP 5: Indexes for techcards
    # ============================================================
    op.create_index('idx_techcards_user_id', 'techcards', ['user_id'])
    op.create_index('idx_techcards_car_id', 'techcards', ['car_id'])
    op.create_index('idx_techcards_diagnosis_id', 'techcards', ['diagnosis_id'])
    op.create_index('idx_techcards_status', 'techcards', ['status'],
                    postgresql_where=sa.text("status IN ('ready', 'generating', 'pending')"))

    # ============================================================
    # STEP 6: Comments
    # ============================================================
    op.execute("""
        COMMENT ON TABLE techcards IS 'Технологические карты ремонта (DOCX)';
        COMMENT ON COLUMN techcards.docx_url IS 'URL для скачивания DOCX. Пустая строка при status=pending/generating.';
        COMMENT ON COLUMN techcards.docx_url_expires_at IS 'TTL 7 дней: после этой даты ссылка инвалидируется';
        COMMENT ON COLUMN techcards.download_count IS 'Счётчик скачиваний для аналитики (D2.3)';
        COMMENT ON COLUMN techcards.status IS 'Лайфцикл техкарты: pending→generating→{ready|failed}→{downloaded|expired}→archived';
    """)

    op.execute("""
        COMMENT ON TABLE techcard_parts IS 'Запчасти в техкарте (хранит snapshot)';
    """)


def downgrade() -> None:
    # Drop indexes
    op.execute("DROP INDEX IF EXISTS idx_techcard_parts_part_id")
    op.execute("DROP INDEX IF EXISTS idx_techcards_status")
    op.execute("DROP INDEX IF EXISTS idx_techcards_diagnosis_id")
    op.execute("DROP INDEX IF EXISTS idx_techcards_car_id")
    op.execute("DROP INDEX IF EXISTS idx_techcards_user_id")

    # Drop triggers
    op.execute("DROP TRIGGER IF EXISTS trg_techcards_updated_at ON techcards")

    # Drop constraints
    op.execute("DROP CONSTRAINT IF EXISTS chk_techcard_parts_price ON techcard_parts")
    op.execute("DROP CONSTRAINT IF EXISTS fk_techcard_parts_techcard ON techcard_parts")
    op.execute("DROP CONSTRAINT IF EXISTS chk_techcards_download_count ON techcards")
    op.execute("DROP CONSTRAINT IF EXISTS chk_techcards_status_values ON techcards")
    op.execute("DROP CONSTRAINT IF EXISTS fk_techcards_diagnosis_id ON techcards")
    op.execute("DROP CONSTRAINT IF EXISTS fk_techcards_car_id ON techcards")
    op.execute("DROP CONSTRAINT IF EXISTS fk_techcards_user_id ON techcards")

    # Drop tables (techcard_parts first due to FK)
    op.drop_table('techcard_parts')
    op.drop_table('techcards')
