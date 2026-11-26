"""m015: Parts Catalog

Creates the parts catalog table with GIN-indexed compatibility JSON.
This table is REQUIRED for the Parts Search feature (MVP Sprint 2-3).

Key fields:
  - part_id (UUID PK)
  - brand (indexed)
  - article (indexed, unique per brand)
  - name, description
  - compatibility_json (GIN indexed: car_ids, makes, models, years)
  - price, original_price
  - availability (ENUM: IN_STOCK/LOW/OUT_OF_STOCK)
  - is_active (partial index)

Downgrade: DROP TABLE parts CASCADE

Generated: 2026-10-02 (Sprint 2.1 - Gap Remediation)
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

#_revision_ = 'm015'
#down_revision = 'm014'  # m014_diagnosis_constraints


def upgrade() -> None:
    # Create parts table
    op.create_table(
        'parts',
        sa.Column('part_id', sa.dialects.postgresql.UUID(), nullable=False),
        sa.Column('brand', sa.String(100), nullable=False),
        sa.Column('article', sa.String(50), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('compatibility_json', postgresql.JSONB(), nullable=False, server_default='{}'),
        sa.Column('price', sa.Numeric(10, 2), nullable=False),
        sa.Column('original_price', sa.Numeric(10, 2), nullable=True),
        sa.Column('availability', sa.String(20), nullable=False, server_default='IN_STOCK'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP(), nullable=False, server_default=sa.text('NOW()')),
        sa.PrimaryKeyConstraint('part_id'),
        sa.CheckConstraint('price > 0', name='chk_parts_price_positive'),
        sa.CheckConstraint(
            'original_price IS NULL OR original_price >= price',
            name='chk_parts_original_price_ge'
        ),
        sa.CheckConstraint(
            "availability IN ('IN_STOCK', 'LOW', 'OUT_OF_STOCK')",
            name='chk_parts_availability_enum'
        ),
        sa.CheckConstraint(
            "article ~ '^[A-Z0-9\\-]+$'",
            name='chk_parts_article_format'
        ),
        sa.CheckConstraint(
            "LENGTH(article) BETWEEN 3 AND 50",
            name='chk_parts_article_length'
        ),
        sa.CheckConstraint(
            "LENGTH(name) BETWEEN 1 AND 255",
            name='chk_parts_name_length'
        ),
        sa.CheckConstraint(
            "LENGTH(brand) BETWEEN 1 AND 100",
            name='chk_parts_brand_length'
        ),
    )

    # Indexes
    op.create_index('idx_parts_brand', 'parts', ['brand'])
    op.create_index('idx_parts_article', 'parts', ['article'])
    op.create_index('idx_parts_brand_article', 'parts', ['brand', 'article'], unique=True)
    op.create_index('idx_parts_compatibility', 'parts', ['compatibility_json'], postgresql_using='gin')
    op.create_index('idx_parts_active', 'parts', ['is_active'], postgresql_where=sa.text("is_active = true"))

    # Auto-update trigger (reuse from m009)
    op.execute("""
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.create_trigger(
        'trg_parts_updated_at',
        'BEFORE',
        'UPDATE',
        'ON',
        'parts',
        'FOR EACH ROW',
        'EXECUTE FUNCTION update_updated_at_column()'
    )


def downgrade() -> None:
    op.drop_trigger('trg_parts_updated_at', 'parts')
    op.drop_table('parts')
