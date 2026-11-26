"""
M018: Add is_primary Column to Cars
v14 (G-03 Fix — Sprint 21 Foundation)
- Add is_primary BOOLEAN DEFAULT false to cars table
- Create unique partial index: one primary car per user
- Set first car per user as primary (migrate existing data)

Refs:
- G-03: `is_primary` on Car frozen per RULE-4 — MISSING from migration
- M002: cars table base (no is_primary)
- 02-Data-Model.md §2.3
"""

from alembic import op
import sqlalchemy as sa

revision = 'm018_add_is_primary'
down_revision = 'm016_pgvector_schema'
branch_labels = ('cars',)
depends_on = None


def upgrade() -> None:
    # Step 1: Add is_primary column (default false)
    op.add_column('cars', sa.Column('is_primary', sa.BOOLEAN(), nullable=False, server_default='false'))

    # Step 2: Set first car per user as primary (by created_at ASC)
    # This ensures every user has exactly one primary car
    op.execute("""
        UPDATE cars c SET is_primary = TRUE
        FROM (
            SELECT DISTINCT ON (user_id) id
            FROM cars
            ORDER BY user_id, created_at ASC
        ) first_car
        WHERE c.id = first_car.id;
    """)

    # Step 3: Create unique partial index (one primary per user)
    op.execute("""
        CREATE UNIQUE INDEX idx_cars_unique_primary
        ON cars(user_id)
        WHERE is_primary = true;
    """)

    # Step 4: Add comment
    op.execute("""
        COMMENT ON COLUMN cars.is_primary IS 'User-specified primary car (one per user). Enforced by idx_cars_unique_primary partial index.';
    """)


def downgrade() -> None:
    # Step 1: Drop partial index
    op.execute("DROP INDEX IF EXISTS idx_cars_unique_primary")

    # Step 2: Remove is_primary column
    op.drop_column('cars', 'is_primary')
