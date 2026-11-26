"""
M019: Service Prices Table — Monetization Catalog
v14 (G-07 Fix — Sprint 22 Foundation)
- Create service_prices table for monetization catalog
- Admin CRUD: list, create, update, delete (admin role)
- Public: list (for frontend price display)

Refs:
- G-07: service_prices table missing — monetization can't work
- BRD-07: Monetization (No LK)
- 02-Data-Model.md (monetization section)
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = 'm019_service_prices'
down_revision = 'm018_add_is_primary'
branch_labels = ('service_prices',)
depends_on = None


def upgrade() -> None:
    # Step 1: Create service_prices table
    op.create_table(
        'service_prices',
        sa.Column('id', sa.dialects.postgresql.UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('name', sa.String(200), nullable=False, comment='Service name (e.g., "Diagnosis", "Techcard DOCX")'),
        sa.Column('code', sa.String(50), nullable=False, comment='Machine-readable code (e.g., "DIAGNOSIS")'),
        sa.Column('description', sa.Text(), nullable=True, comment='Human-readable description'),
        sa.Column('amount', sa.Numeric(10, 2), nullable=False, comment='Price in RUB'),
        sa.Column('currency', sa.String(3), nullable=False, server_default='RUB', comment='ISO currency code'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true', comment='Active in catalog'),
        sa.Column('metadata', postgresql.JSONB(), nullable=True, server_default='{}', comment='Extra data: category, duration, etc.'),
        sa.Column('created_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
    )

    # Step 2: Constraints
    op.create_check_constraint(
        'chk_service_prices_amount_positive',
        'service_prices',
        'amount > 0',
    )
    op.create_unique_constraint(
        'uq_service_prices_code',
        'service_prices',
        ['code'],
    )
    op.create_index(
        'idx_service_prices_active',
        'service_prices',
        ['is_active'],
        postgresql_where=sa.text('is_active = true'),
    )

    # Step 3: Auto-update trigger
    op.execute("""
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)
    op.execute("""
        CREATE TRIGGER trg_service_prices_updated_at
            BEFORE UPDATE ON service_prices
            FOR EACH ROW
            EXECUTE FUNCTION update_updated_at_column();
    """)

    # Step 4: Seed default services
    op.execute("""
        INSERT INTO service_prices (name, code, description, amount, metadata) VALUES
        ('AI-диагностика', 'DIAGNOSIS', 'AI-диагностика по описанию симптомов с генерацией техкарты', 0.00, '{"category": "diagnosis", "is_free_trial": true}'::jsonb),
        ('Техкарта DOCX', 'TECHCARD_DOCX', 'Генерация технической карты в формате DOCX', 299.00, '{"category": "techcard"}'::jsonb),
        ('Расширенная диагностика', 'ADVANCED_DIAGNOSIS', 'Диагностика с уточняющими вопросами и рекомендациями по запчастям', 599.00, '{"category": "diagnosis"}'::jsonb)
    ON CONFLICT (code) DO NOTHING;
    """)

    # Step 5: Comments
    op.execute("""
        COMMENT ON TABLE service_prices IS 'Каталог услуг для монетизации (BRD-07). Используется для валидации payment.amount_snapshot.';
        COMMENT ON COLUMN service_prices.amount IS 'Цена в RUB. Сервер-сайдерная валидация: payment.amount_snapshot == service_prices.amount';
        COMMENT ON COLUMN service_prices.metadata IS 'Доп. данные: категория, длительность, free_trial';
    """)


def downgrade() -> None:
    op.execute("DROP TRIGGER IF EXISTS trg_service_prices_updated_at ON service_prices")
    op.execute("DROP FUNCTION IF EXISTS update_updated_at_column()")
    op.execute("DROP INDEX IF EXISTS idx_service_prices_active")
    op.execute("DROP TABLE IF EXISTS service_prices")
