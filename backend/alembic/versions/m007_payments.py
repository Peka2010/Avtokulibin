"""
M007: Payments Table
v14 (Base Tables)
- Create payments table with amount_snapshot (CF-28)
- Create indexes for payment queries

Refs:
- 02-Data-Model.md §2.11
"""

from alembic import op
import sqlalchemy as sa

revision = 'm007_payments'
down_revision = 'm006_knowledge_base'
branch_labels = ('payments',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: payments table
    # ============================================================
    op.create_table(
        'payments',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('user_id', sa.UUID(), nullable=True),
        sa.Column('amount', sa.FLOAT(), nullable=False),
        # CF-28 (v14): Snapshot of amount at payment initiation time.
        # Server-side validation ensures amount matches service_prices catalog.
        sa.Column('amount_snapshot', sa.FLOAT(), nullable=False),
        sa.Column('currency', sa.TEXT(), nullable=False, server_default='RUB'),
        sa.Column('payment_method', sa.TEXT(), nullable=False),
        sa.Column('status', sa.TEXT(), nullable=False, server_default='pending'),
        sa.Column('transaction_id', sa.TEXT(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('paid_at', sa.TIMESTAMP(with_timezone=True), nullable=True),
    )

    # Foreign key
    op.execute("""
        ALTER TABLE payments
        ADD CONSTRAINT fk_payments_user_id
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL;
    """)

    # ============================================================
    # STEP 2: CHECK constraints
    # ============================================================
    op.execute("""
        ALTER TABLE payments
        ADD CONSTRAINT chk_payments_amount
        CHECK (amount > 0);
    """)

    op.execute("""
        ALTER TABLE payments
        ADD CONSTRAINT chk_payments_amount_snapshot
        CHECK (amount_snapshot > 0);
    """)

    op.execute("""
        ALTER TABLE payments
        ADD CONSTRAINT chk_payments_currency
        CHECK (currency = 'RUB');
    """)

    op.execute("""
        ALTER TABLE payments
        ADD CONSTRAINT chk_payments_payment_method
        CHECK (payment_method IN ('SBP', 'card', 'wallet'));
    """)

    op.execute("""
        ALTER TABLE payments
        ADD CONSTRAINT chk_payments_status
        CHECK (status IN ('pending', 'processing', 'paid', 'failed', 'refunded'));
    """)

    # ============================================================
    # STEP 3: Indexes
    # ============================================================
    op.create_index('idx_payments_user_id', 'payments', ['user_id'])
    op.create_index('idx_payments_status', 'payments', ['status'])
    op.create_index('idx_payments_created_at', 'payments', ['created_at DESC'])

    # ============================================================
    # STEP 4: Comments
    # ============================================================
    op.execute("""
        COMMENT ON TABLE payments IS 'Платежи (монетизация для бизнеса)';
        COMMENT ON COLUMN payments.amount IS 'Current amount (may be updated for refunds)';
        COMMENT ON COLUMN payments.amount_snapshot IS 'CF-28 (v14): Immutable historical record of amount at payment initiation time';
        COMMENT ON COLUMN payments.transaction_id IS 'SBP/Provider transaction ID (VARCHAR for non-UUID providers)';
    """)


def downgrade() -> None:
    # Drop indexes
    op.execute("DROP INDEX IF EXISTS idx_payments_created_at")
    op.execute("DROP INDEX IF EXISTS idx_payments_status")
    op.execute("DROP INDEX IF EXISTS idx_payments_user_id")

    # Drop constraints
    op.execute("DROP CONSTRAINT IF EXISTS chk_payments_status ON payments")
    op.execute("DROP CONSTRAINT IF EXISTS chk_payments_payment_method ON payments")
    op.execute("DROP CONSTRAINT IF EXISTS chk_payments_currency ON payments")
    op.execute("DROP CONSTRAINT IF EXISTS chk_payments_amount_snapshot ON payments")
    op.execute("DROP CONSTRAINT IF EXISTS chk_payments_amount ON payments")
    op.execute("DROP CONSTRAINT IF EXISTS fk_payments_user_id ON payments")

    # Drop table
    op.drop_table('payments')
