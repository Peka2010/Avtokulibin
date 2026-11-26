"""
M005: Collections and Collection Parts
v14 (Base Tables)
- Create collections table
- Create collection_parts junction table
- FKs to users and cars

Refs:
- 02-Data-Model.md §2.7
- 02-Data-Model.md §2.8
"""

from alembic import op
import sqlalchemy as sa

revision = 'm005_collections'
down_revision = 'm004_techcards'
branch_labels = ('collections',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: collections table
    # ============================================================
    op.create_table(
        'collections',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('car_id', sa.UUID(), nullable=True),
        sa.Column('name', sa.TEXT(), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
    )

    # Foreign keys
    op.execute("""
        ALTER TABLE collections
        ADD CONSTRAINT fk_collections_user_id
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
    """)

    op.execute("""
        ALTER TABLE collections
        ADD CONSTRAINT fk_collections_car_id
        FOREIGN KEY (car_id) REFERENCES cars(id) ON DELETE SET NULL;
    """)

    # CHECK constraint
    op.execute("""
        ALTER TABLE collections
        ADD CONSTRAINT chk_collections_name_length
        CHECK (length(name) <= 200);
    """)

    op.create_index('idx_collections_user_id', 'collections', ['user_id'])

    # ============================================================
    # STEP 2: collection_parts junction table
    # ============================================================
    op.create_table(
        'collection_parts',
        sa.Column('collection_id', sa.UUID(), nullable=False),
        sa.Column('part_id', sa.UUID(), nullable=False),
        sa.Column('part_name', sa.TEXT(), nullable=False),
        sa.Column('article', sa.TEXT(), nullable=False),
        sa.Column('price', sa.FLOAT(), nullable=False),
        sa.PrimaryKeyConstraint('collection_id', 'part_id'),
    )

    op.execute("""
        ALTER TABLE collection_parts
        ADD CONSTRAINT fk_collection_parts_collection
        FOREIGN KEY (collection_id) REFERENCES collections(id) ON DELETE CASCADE;
    """)

    op.execute("""
        ALTER TABLE collection_parts
        ADD CONSTRAINT chk_collection_parts_price
        CHECK (price >= 0);
    """)

    op.create_index('idx_collection_parts_part_id', 'collection_parts', ['part_id'])

    # ============================================================
    # STEP 3: Comments
    # ============================================================
    op.execute("""
        COMMENT ON TABLE collections IS 'Сохранённые подборки запчастей';
    """)

    op.execute("""
        COMMENT ON TABLE collection_parts IS 'Запчасти в подборке (хранит snapshot)';
    """)


def downgrade() -> None:
    # Drop indexes
    op.execute("DROP INDEX IF EXISTS idx_collection_parts_part_id")
    op.execute("DROP INDEX IF EXISTS idx_collections_user_id")

    # Drop constraints
    op.execute("DROP CONSTRAINT IF EXISTS chk_collection_parts_price ON collection_parts")
    op.execute("DROP CONSTRAINT IF EXISTS fk_collection_parts_collection ON collection_parts")
    op.execute("DROP CONSTRAINT IF EXISTS chk_collections_name_length ON collections")
    op.execute("DROP CONSTRAINT IF EXISTS fk_collections_car_id ON collections")
    op.execute("DROP CONSTRAINT IF EXISTS fk_collections_user_id ON collections")

    # Drop tables
    op.drop_table('collection_parts')
    op.drop_table('collections')
