"""
M006: Knowledge Base and Diagnosis KB References
v14 (Base Tables)
- Create kb_entries table with vector embedding column
- Create diagnosis_kb_refs junction table
- Create indexes for vector search

Refs:
- 02-Data-Model.md §2.9
- 02-Data-Model.md §2.10
"""

from alembic import op
import sqlalchemy as sa

revision = 'm006_knowledge_base'
down_revision = 'm005_collections'
branch_labels = ('knowledge_base',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: kb_entries table
    # ============================================================
    op.create_table(
        'kb_entries',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('make', sa.TEXT(), nullable=False),
        sa.Column('model', sa.TEXT(), nullable=False),
        sa.Column('year', sa.INTEGER(), nullable=False),
        sa.Column('status', sa.TEXT(), nullable=False, server_default='draft'),
        sa.Column('symptoms', sa.JSONB(), nullable=False, server_default='[]'),
        sa.Column('diagnosis', sa.TEXT(), nullable=False),
        sa.Column('solution', sa.TEXT(), nullable=False),
        sa.Column('parts_refs', sa.JSONB(), nullable=False, server_default='[]'),
        sa.Column('embedding', sa.TEXT(), nullable=True),  # vector type stored as TEXT for pgvector
        sa.Column('created_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
    )

    # CHECK constraint for status
    op.execute("""
        ALTER TABLE kb_entries
        ADD CONSTRAINT chk_kb_entries_status
        CHECK (status IN ('draft', 'published', 'archived', 'deleted'));
    """)

    # CHECK constraint for year
    op.execute("""
        ALTER TABLE kb_entries
        ADD CONSTRAINT chk_kb_entries_year
        CHECK (year BETWEEN 1950 AND 2030);
    """)

    # Triggers
    op.execute("""
        CREATE TRIGGER trg_kb_entries_updated_at
            BEFORE UPDATE ON kb_entries
            FOR EACH ROW
            EXECUTE FUNCTION update_updated_at_column();
    """)

    # Indexes
    op.create_index('idx_kb_entries_make_model', 'kb_entries', ['make', 'model', 'year'])
    # ivfflat index for vector search (requires vector extension)
    op.execute("""
        CREATE INDEX idx_kb_entries_embedding ON kb_entries USING ivfflat (embedding vector_cosine_ops)
        WITH (lists = 100);
    """)

    # ============================================================
    # STEP 2: diagnosis_kb_refs table
    # ============================================================
    op.create_table(
        'diagnosis_kb_refs',
        sa.Column('diagnosis_id', sa.UUID(), nullable=False),
        sa.Column('kb_entry_id', sa.UUID(), nullable=False),
        sa.Column('relevance_score', sa.FLOAT(), nullable=False),
        sa.PrimaryKeyConstraint('diagnosis_id', 'kb_entry_id'),
    )

    op.execute("""
        ALTER TABLE diagnosis_kb_refs
        ADD CONSTRAINT fk_diag_kb_refs_diagnosis
        FOREIGN KEY (diagnosis_id) REFERENCES diagnoses(id) ON DELETE CASCADE;
    """)

    op.execute("""
        ALTER TABLE diagnosis_kb_refs
        ADD CONSTRAINT fk_diag_kb_refs_kb_entry
        FOREIGN KEY (kb_entry_id) REFERENCES kb_entries(id) ON DELETE RESTRICT;
    """)

    op.execute("""
        ALTER TABLE diagnosis_kb_refs
        ADD CONSTRAINT chk_diag_kb_refs_relevance
        CHECK (relevance_score >= 0.0 AND relevance_score <= 1.0);
    """)

    op.create_index('idx_diag_kb_refs_diag', 'diagnosis_kb_refs', ['diagnosis_id'])
    op.create_index('idx_diag_kb_refs_kb', 'diagnosis_kb_refs', ['kb_entry_id'])

    # ============================================================
    # STEP 3: Comments
    # ============================================================
    op.execute("""
        COMMENT ON TABLE kb_entries IS 'База знаний: классифицированные кейсы';
        COMMENT ON COLUMN kb_entries.embedding IS '1536-мерный вектор от GigaChat (gigachat:default). При смене модели — миграция через ALTER TABLE ALTER COLUMN embedding TYPE vector(new_dim)';
    """)

    op.execute("""
        COMMENT ON TABLE diagnosis_kb_refs IS 'Связь диагностики с кейсами БЗ (RAG result)';
    """)

    # Note: pgvector embedding type migration
    # The column is created as TEXT initially to support the vector extension
    # If the vector extension provides a proper vector type, it can be altered:
    # ALTER TABLE kb_entries ALTER COLUMN embedding TYPE vector(1536) USING embedding::vector;


def downgrade() -> None:
    # Drop indexes
    op.execute("DROP INDEX IF EXISTS idx_diag_kb_refs_kb")
    op.execute("DROP INDEX IF EXISTS idx_diag_kb_refs_diag")
    op.execute("DROP INDEX IF EXISTS idx_kb_entries_embedding")
    op.execute("DROP INDEX IF EXISTS idx_kb_entries_make_model")

    # Drop triggers
    op.execute("DROP TRIGGER IF EXISTS trg_kb_entries_updated_at ON kb_entries")

    # Drop constraints
    op.execute("DROP CONSTRAINT IF EXISTS chk_diag_kb_refs_relevance ON diagnosis_kb_refs")
    op.execute("DROP CONSTRAINT IF EXISTS fk_diag_kb_refs_kb_entry ON diagnosis_kb_refs")
    op.execute("DROP CONSTRAINT IF EXISTS fk_diag_kb_refs_diagnosis ON diagnosis_kb_refs")
    op.execute("DROP CONSTRAINT IF EXISTS chk_kb_entries_year ON kb_entries")
    op.execute("DROP CONSTRAINT IF EXISTS chk_kb_entries_status ON kb_entries")

    # Drop tables
    op.drop_table('diagnosis_kb_refs')
    op.drop_table('kb_entries')
