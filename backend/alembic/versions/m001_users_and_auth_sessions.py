"""
M001: Users and Auth Sessions
v14 (Base Tables)
- Create users table with PII encryption columns + lock/suspension fields
- Create auth_sessions table with status ENUM
- Create user-level indexes

Refs:
- 02-Data-Model.md §2.1 (users)
- 02-Data-Model.md §2.2 (auth_sessions)
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = 'm001_users_and_auth_sessions'
down_revision = 'm000_extensions'
branch_labels = ('users',)
depends_on = None


def upgrade() -> None:
    # ============================================================
    # STEP 1: auth_session_status ENUM
    # ============================================================
    op.execute("""
        CREATE TYPE auth_session_status AS ENUM (
            'active', 'revoked', 'expired'
        );
    """)

    # ============================================================
    # STEP 2: users table
    # ============================================================
    op.create_table(
        'users',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('phone_encrypted', sa.BYTEA(), nullable=False),
        sa.Column('phone_index', sa.TEXT(), nullable=False),
        sa.Column('password_hash', sa.TEXT(), nullable=True),
        sa.Column('has_password', sa.BOOLEAN(), nullable=False, server_default='false'),
        sa.Column('has_biometric', sa.BOOLEAN(), nullable=False, server_default='false'),
        sa.Column('first_login_at', sa.TIMESTAMP(with_timezone=True), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('is_locked', sa.BOOLEAN(), nullable=False, server_default='false'),
        sa.Column('locked_until', sa.TIMESTAMP(with_timezone=True), nullable=True),
        sa.Column('is_suspended', sa.BOOLEAN(), nullable=False, server_default='false'),
        sa.Column('suspended_reason', sa.TEXT(), nullable=True),
    )

    op.execute(r"""
        ALTER TABLE users
        ADD CONSTRAINT chk_users_phone_index_format
        CHECK (phone_index ~ '^\+[1-9][0-9]{6,14}$');
    """)

    # ============================================================
    # STEP 3: auth_sessions table
    # ============================================================
    op.create_table(
        'auth_sessions',
        sa.Column('id', sa.UUID(), server_default=sa.text('gen_random_uuid()'), primary_key=True),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('refresh_token', sa.TEXT(), nullable=False),
        sa.Column('device_info', sa.JSONB(), nullable=True),
        sa.Column('status', sa.TEXT(), nullable=False, server_default='active'),
        sa.Column('created_at', sa.TIMESTAMP(with_timezone=True), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('expires_at', sa.TIMESTAMP(with_timezone=True), nullable=False),
    )

    # Foreign key
    op.execute("""
        ALTER TABLE auth_sessions
        ADD CONSTRAINT fk_auth_sessions_user_id
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;
    """)

    op.execute("""
        ALTER TABLE auth_sessions
        ADD CONSTRAINT chk_auth_sessions_status
        CHECK (status IN ('active', 'revoked', 'expired'));
    """)

    # ============================================================
    # STEP 4: Indexes
    # ============================================================
    op.create_index('idx_users_phone_index', 'users', ['phone_index'], unique=True)
    op.create_index('idx_users_phone_trgm', 'users', ['phone_index'], unique=False, postgresql_using='gin',
                    postgresql_ops={'phone_index': 'gin_trgm_ops'})
    op.create_index('idx_users_created_at', 'users', ['created_at DESC'])

    op.create_index('idx_auth_sessions_user_id', 'auth_sessions', ['user_id'])
    op.create_index('idx_auth_sessions_user_status', 'auth_sessions', ['user_id', 'status'])
    op.create_index('idx_auth_sessions_expires_at', 'auth_sessions', ['expires_at'],
                    postgresql_where=sa.text("status = 'active'"))

    # ============================================================
    # STEP 5: Triggers
    # ============================================================
    op.execute("""
        CREATE TRIGGER trg_users_updated_at
            BEFORE UPDATE ON users
            FOR EACH ROW
            EXECUTE FUNCTION update_updated_at_column();
    """)

    # ============================================================
    # STEP 6: Comments
    # ============================================================
    op.execute("""
        COMMENT ON TABLE users IS 'Пользователи системы (152-ФЗ compliant)';
        COMMENT ON COLUMN users.phone_encrypted IS 'Зашифрованный номер телефона (pgcrypto AES-256). Расшифровка только через API service account';
        COMMENT ON COLUMN users.phone_index IS 'PLAINTEXT E.164 number for UNIQUE constraint + index lookup. Protected by PG disk encryption / volume encryption (not pgcrypto). Requires audit logging on access.';
        COMMENT ON COLUMN users.password_hash IS 'NULL если только SMS-аутентификация';
        COMMENT ON COLUMN users.first_login_at IS 'Первый успешный login (null = аккаунт создан, но не авторизован)';
        COMMENT ON COLUMN users.is_locked IS 'Account locked due to failed auth attempts (max 5)';
        COMMENT ON COLUMN users.locked_until IS 'Unlock timestamp (NULL = not locked)';
        COMMENT ON COLUMN users.is_suspended IS 'Suspended by admin/support';
        COMMENT ON COLUMN users.suspended_reason IS 'Reason for suspension';
    """)

    op.execute("""
        COMMENT ON TABLE auth_sessions IS 'Сессии аутентификации (refresh tokens)';
        COMMENT ON COLUMN auth_sessions.refresh_token IS 'SHA-256 хэш токена для хранения';
        COMMENT ON COLUMN auth_sessions.status IS 'Лайфцикл сессии: active → revoked/expired';
        COMMENT ON COLUMN auth_sessions.expires_at IS 'TTL: 30 дней';
    """)


def downgrade() -> None:
    # Drop indexes
    op.execute("DROP INDEX IF EXISTS idx_auth_sessions_expires_at")
    op.execute("DROP INDEX IF EXISTS idx_auth_sessions_user_status")
    op.execute("DROP INDEX IF EXISTS idx_auth_sessions_user_id")
    op.execute("DROP INDEX IF EXISTS idx_users_phone_trgm")
    op.execute("DROP INDEX IF EXISTS idx_users_phone_index")
    op.execute("DROP INDEX IF EXISTS idx_users_created_at")

    # Drop triggers
    op.execute("DROP TRIGGER IF EXISTS trg_users_updated_at ON users")

    # Drop tables
    op.drop_table('auth_sessions')
    op.drop_table('users')

    # Drop ENUM type
    op.execute("DROP TYPE IF EXISTS auth_session_status")
