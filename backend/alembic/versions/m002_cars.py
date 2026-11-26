"""
M002: Cars Table
v14 (Base Tables)
- Create cars table with PII encryption for VIN
- Create unique constraints for VIN vs non-VIN cars
- Create indexes

Refs:
- 02-Data-Model.md §2.3
"""

from alembic import op
import sqlalchemy as sa

revision = 'm002_cars'
down_revision = 'm001_users_and_auth_sessions'
branch_labels = ('cars',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: cars table
    # ============================================================
    op.create_table(
        'cars',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('make', sa.TEXT(), nullable=False),
        sa.Column('model', sa.TEXT(), nullable=False),
        sa.Column('year', sa.INTEGER(), nullable=False),
        sa.Column('vin_encrypted', sa.BYTEA(), nullable=True),
        sa.Column('vin_index', sa.TEXT(), nullable=True),
        sa.Column('body_type', sa.TEXT(), nullable=True),
        sa.Column('engine', sa.TEXT(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
    )

    # Foreign key
    op.execute("""
        ALTER TABLE cars
        ADD CONSTRAINT fk_cars_user_id
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
    """)

    # ============================================================
    # STEP 2: CHECK constraints
    # ============================================================
    op.execute("""
        ALTER TABLE cars
        ADD CONSTRAINT chk_cars_year_range
        CHECK (year BETWEEN 1950 AND 2030);
    """)

    op.execute("""
        ALTER TABLE cars
        ADD CONSTRAINT chk_cars_body_type
        CHECK (body_type IS NULL OR body_type IN (
            'sedan', 'suv', 'hatchback', 'wagon',
            'coupe', 'minivan', 'truck', 'other'
        ));
    """)

    # ============================================================
    # STEP 3: Unique constraints (VIN vs non-VIN)
    # ============================================================
    # Cars without VIN: unique by (user_id, make, model, year)
    op.execute("""
        CREATE UNIQUE INDEX idx_cars_unique_no_vin
        ON cars(user_id, make, model, year)
        WHERE vin_index IS NULL;
    """)

    # Cars with VIN: unique by (user_id, vin_index)
    op.execute("""
        CREATE UNIQUE INDEX idx_cars_unique_vin
        ON cars(user_id, vin_index)
        WHERE vin_index IS NOT NULL;
    """)

    # ============================================================
    # STEP 4: Regular indexes
    # ============================================================
    op.create_index('idx_cars_make_model', 'cars', ['make', 'model', 'year'])
    op.create_index('idx_cars_user_id', 'cars', ['user_id'])

    # ============================================================
    # STEP 5: Comments
    # ============================================================
    op.execute("""
        COMMENT ON TABLE cars IS 'Автомобили пользователей (152-ФЗ compliant)';
        COMMENT ON COLUMN cars.vin_encrypted IS 'Зашифрованный VIN (pgcrypto AES-256). NULL если VIN не указан';
        COMMENT ON COLUMN cars.vin_index IS 'VIN для индексации и проверки уникальности (17 chars, [A-HJ-NPR-Z0-9])';
    """)


def downgrade() -> None:
    # Drop indexes
    op.execute("DROP INDEX IF EXISTS idx_cars_user_id")
    op.execute("DROP INDEX IF EXISTS idx_cars_make_model")
    op.execute("DROP INDEX IF EXISTS idx_cars_unique_vin")
    op.execute("DROP INDEX IF EXISTS idx_cars_unique_no_vin")

    # Drop constraints
    op.execute("DROP CONSTRAINT IF EXISTS chk_cars_body_type ON cars")
    op.execute("DROP CONSTRAINT IF EXISTS chk_cars_year_range ON cars")
    op.execute("DROP CONSTRAINT IF EXISTS fk_cars_user_id ON cars")

    # Drop table
    op.drop_table('cars')
