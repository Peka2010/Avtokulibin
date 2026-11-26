"""
M000: Database Extensions and Helper Functions
v14 (Base Infrastructure)
- Create pgcrypto extension for PII encryption (152-ФЗ compliance)
- Create vector extension for GigaChat embeddings (pgvector)
- Create pg_trgm extension for GIN text search
- Create encrypt_pii / decrypt_pii functions (PgBouncer-compatible)
- Create update_updated_at_column() trigger function

Refs:
- 02-Data-Model.md §2.1 (users)
- 02-Data-Model.md §2.9 (kb_entries)
- 152-ФЗ PII compliance
"""

from alembic import op
import sqlalchemy as sa

revision = 'm000_extensions'
down_revision = None
branch_labels = ('extensions',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: Extensions
    # ============================================================

    # pgcrypto — PII encryption (AES-256) for 152-ФЗ compliance
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")

    # vector — GigaChat embedding support (1536 dims)
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    # pg_trgm — GIN index for partial text search
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    # ============================================================
    # STEP 2: Helper Functions
    # ============================================================

    # PII encryption — parameterized key for PgBouncer transaction pooling
    # Key is injected by application from environment/Vault, NOT via SET session
    op.execute("""
        CREATE OR REPLACE FUNCTION encrypt_pii(data TEXT, key TEXT)
        RETURNS BYTEA AS $$
        BEGIN
            RETURN pgp_sym_encrypt(data, key);
        END;
        $$ LANGUAGE plpgsql SECURITY DEFINER;
    """)

    op.execute("""
        CREATE OR REPLACE FUNCTION decrypt_pii(data BYTEA, key TEXT)
        RETURNS TEXT AS $$
        BEGIN
            RETURN pgp_sym_decrypt(data, key);
        END;
        $$ LANGUAGE plpgsql SECURITY DEFINER;
    """)

    # Auto-update updated_at trigger function (shared across all tables)
    op.execute("""
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    # ============================================================
    # STEP 3: Comments
    # ============================================================

    op.execute("""
        COMMENT ON FUNCTION encrypt_pii(TEXT, TEXT)
        IS 'AES-256 encryption for PII. Key parameterized for PgBouncer transaction pooling.';
    """)

    op.execute("""
        COMMENT ON FUNCTION decrypt_pii(BYTEA, TEXT)
        IS 'AES-256 decryption for PII. Key parameterized for PgBouncer transaction pooling.';
    """)

    op.execute("""
        COMMENT ON FUNCTION update_updated_at_column()
        IS 'Trigger function: sets updated_at = NOW() on UPDATE';
    """)


def downgrade() -> None:
    # Reverse helper functions (extensions are usually kept)
    op.execute("DROP FUNCTION IF EXISTS update_updated_at_column()")
    op.execute("DROP FUNCTION IF EXISTS decrypt_pii(BYTEA, TEXT)")
    op.execute("DROP FUNCTION IF EXISTS encrypt_pii(TEXT, TEXT)")

    # Extensions typically NOT dropped in production
    # op.execute("DROP EXTENSION IF EXISTS pg_trgm")
    # op.execute("DROP EXTENSION IF EXISTS vector")
    # op.execute("DROP EXTENSION IF EXISTS pgcrypto")
