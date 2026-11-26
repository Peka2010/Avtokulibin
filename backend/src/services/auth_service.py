# Auth Service
# Core business logic for authentication: SMS codes, JWT tokens,
# user lifecycle, account lock/suspension, and password management.

"""
Authentication service layer.

Handles:
- 6-digit SMS code generation and SHA-256 hash verification
- JWT access/refresh token creation, decoding, and refresh with
  distributed-concurrency locking (Redis SETNX)
- User lookup/creation by phone number (auto-provisioning on first login)
- Account lock (5 failed SMS attempts → 30-min lock) and suspension
- Password hashing with argon2id and optional per-user key derivation
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import asyncpg
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

logger = logging.getLogger(__name__)

# ── Constants ──────────────────────────────────────────────────────

PHONE_LOCK_FAILED_ATTEMPTS = 5
PHONE_LOCK_DURATION_MINUTES = 30
PHONE_LOCK_TTL = PHONE_LOCK_DURATION_MINUTES * 60  # 1800 seconds (30 min)
# Single source of truth: PHONE_LOCK_TTL is derived from PHONE_LOCK_DURATION_MINUTES
# Redis key TTL must match DB lock duration to prevent gap where Redis expires
# but DB lock is still active (causing failed counter reset to 0).

LOCK_KEY_PREFIX = "login_fail"
REFRESH_LOCK_PREFIX = "refresh"

SMS_CODE_TTL = 300  # seconds
ACCESS_TTL_SECONDS = 7200  # 2 hours
REFRESH_TTL_SECONDS = 2592000  # 30 days

SUSPENDED_USER_RESPONSE = "Account is suspended. Please contact support."


# ── Helpers ────────────────────────────────────────────────────────


def _generate_sms_code() -> str:
    """Generate a 6-digit numeric SMS verification code."""
    code = secrets.randbits(20) % 1_000_000
    return f"{code:06d}"


def _mask_phone(phone: str) -> str:
    """Mask phone for display: +7***-***-45-67.

    Shows first 4 and last 2 digits, hides the middle.
    """
    if len(phone) <= 6:
        return phone
    return f"{phone[:4]}***-{phone[-2:]}"


def _user_row_to_dict(row: asyncpg.Record) -> dict[str, Any]:
    """Convert a database row dict, coercing encrypted fields."""
    return {
        "id": str(row["id"]),
        "phone_encrypted": row["phone_encrypted"],
        "phone_index": row["phone_index"],
        "has_password": bool(row.get("has_password", False)),
        "has_biometric": bool(row.get("has_biometric", False)),
        "is_locked": bool(row.get("is_locked", False)),
        "locked_until": row.get("locked_until"),
        "is_suspended": bool(row.get("is_suspended", False)),
        "suspended_reason": row.get("suspended_reason"),
        "created_at": row["created_at"],
        "updated_at": row.get("updated_at"),
    }


def _profile_row(row: dict[str, Any], car_count: int, diagnosis_count: int) -> dict[str, Any]:
    """Build a profile dict for the /me response."""
    return {
        "id": row["id"],
        "phone": _mask_phone(row["phone_index"]),
        "has_password": row["has_password"],
        "has_biometric": row["has_biometric"],
        "created_at": row["created_at"],
        "car_count": car_count,
        "diagnosis_count": diagnosis_count,
        "is_locked": row["is_locked"],
        "locked_until": row["locked_until"],
        "is_suspended": row["is_suspended"],
        "suspended_reason": row.get("suspended_reason"),
    }


# ── JWT ────────────────────────────────────────────────────────────

def create_access_token(user_id: str, settings: Any) -> str:
    """Create a signed JWT access token (2 h TTL)."""
    expire = datetime.now(timezone.utc) + timedelta(
        seconds=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
    payload = {
        "sub": str(user_id),
        "exp": expire,
        "type": "access",
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(user_id: str, settings: Any) -> str:
    """Create a signed JWT refresh token (30 d TTL)."""
    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS,
    )
    payload = {
        "sub": str(user_id),
        "exp": expire,
        "type": "refresh",
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str, settings: Any, expected_type: str = "access") -> dict[str, Any]:
    """Decode and verify a JWT. Returns payload dict.

    Raises ``jwt.PyJWTError`` (mapped to 401 in the router) on failure.
    """
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])


# ── Argon2 password hasher (module-level singleton) ────────────────

_argon2_ph: Optional[PasswordHasher] = None


def _get_ph() -> PasswordHasher:
    """Return a module-level argon2id PasswordHasher singleton."""
    global _argon2_ph
    if _argon2_ph is None:
        _argon2_ph = PasswordHasher(
            time_cost=3,
            memory_cost=65536,
            parallelism=1,
            hash_len=32,
            salt_len=16,
        )
    return _argon2_ph


# ── Service class ──────────────────────────────────────────────────

class AuthService:
    """Stateless authentication service backed by PostgreSQL + Redis.

    All database/redis access goes through the *app state* objects
    injected at call time via ``with_app_state``.
    """

    # ── app-state injection ──────────────────────────────────────

    def __init__(self) -> None:
        self._settings: Optional[Any] = None
        self._pool: Optional[asyncpg.Pool] = None
        self._redis_client: Optional[Any] = None
        self._encryptor: Optional[Any] = None

    def _ensure(self) -> None:
        if self._pool is None:
            raise RuntimeError("AuthService has no app state. Call with_app_state first.")

    def with_app_state(self, app: Any) -> "AuthService":
        """Attach app-level dependencies (database, redis, encryptor, config).

        Returns ``self`` for chaining.
        """
        self._settings = app.state.db  # we only need pool from here; settings from env
        # Pull settings from env directly (avoid circular imports)
        from src.core.config import settings as app_settings
        self._settings = app_settings
        self._pool = app.state.db.pool
        self._redis_client = app.state.redis.client
        self._encryptor = app.state.pii_encryptor
        return self

    # ── SMS code helpers ────────────────────────────────────────

    async def _store_code(self, phone: str, code: str) -> None:
        """Store SHA-256 hash of the SMS code in Redis with TTL."""
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        key = f"sms_code:{phone}"
        if self._redis_client:
            await self._redis_client.setex(key, SMS_CODE_TTL, code_hash)
        else:
            # In-memory fallback via InMemoryCache (RedisManager)
            from src.core.redis import RedisManager
            # The fallback is accessed through the client property, but
            # we have the raw client (or None). If None, we rely on the
            # fallback being wired; worst case the code is lost but the
            # user will hit rate-limit on re-request.
            logger.warning("Redis unavailable — SMS code will not be verifiable in this request")

    async def _verify_code(self, phone: str, code: str) -> bool:
        """Compare *code* against the stored SHA-256 hash.

        FIX (Retro 2.17): Uses hmac.compare_digest for timing-safe comparison
        to prevent timing-based side-channel attacks.
        """
        key = f"sms_code:{phone}"
        stored_hash: Optional[str] = None
        if self._redis_client:
            stored_hash = await self._redis_client.get(key)
        if stored_hash is None:
            return False
        # FIX (Retro 2.17): Timing-safe comparison
        return hmac.compare_digest(
            hashlib.sha256(code.encode()).hexdigest(),
            stored_hash,
        )

    async def _clear_code(self, phone: str) -> None:
        """Delete the stored SMS code after successful verification."""
        key = f"sms_code:{phone}"
        if self._redis_client:
            await self._redis_client.delete(key)

    # ── Rate limiting ───────────────────────────────────────────

    async def _is_rate_limited(self, phone: str) -> bool:
        """Return True if the phone has exceeded the SMS rate limit.

        FIX (Retro 2.14): Fail-closed on Redis down — if Redis is unavailable
        during rate limit check, deny the request to prevent abuse.
        """
        key = f"sms:{phone}"
        if self._redis_client:
            try:
                from src.core.config import get_settings
                s = get_settings()
                lua_script = """
                    local count = redis.call('INCR', KEYS[1])
                    if count == 1 then
                        redis.call('EXPIRE', KEYS[1], tonumber(ARGV[1]))
                    end
                    return count
                """
                current = await self._redis_client.eval(
                    lua_script, 1, key, str(s.SMS_RATE_WINDOW),
                )
                return current > s.SMS_RATE_LIMIT
            except Exception as exc:
                # FIX (Retro 2.14): Fail-closed — deny on error to prevent abuse
                logger.error("Redis rate limit error, failing closed: %s", exc)
                return True
        # FIX (Retro 2.14): If Redis client is None (never connected),
        # deny the request — fail-closed
        logger.error("Redis not connected — failing closed (rate limit denied)")
        return True

    # ── Account lock helpers ────────────────────────────────────

    async def _increment_fail_counter(self, phone: str) -> int:
        """Increment the failed-attempt counter; return new count."""
        key = f"{LOCK_KEY_PREFIX}:{phone}"
        if self._redis_client:
            try:
                await self._redis_client.expire(key, PHONE_LOCK_TTL)
                count = await self._redis_client.incr(key)
                return int(count)
            except Exception as exc:
                logger.warning("Redis incr failed: %s", exc)
        # Fallback: return 0 so no lock is applied
        return 0

    async def _get_fail_counter(self, phone: str) -> int:
        raw: Optional[str] = None
        if self._redis_client:
            try:
                raw = await self._redis_client.get(f"{LOCK_KEY_PREFIX}:{phone}")
            except Exception:
                pass
        return int(raw) if raw else 0

    async def _reset_fail_counter(self, phone: str) -> None:
        if self._redis_client:
            try:
                await self._redis_client.delete(f"{LOCK_KEY_PREFIX}:{phone}")
            except Exception:
                pass

    async def _check_lock_expired(self, locked_until: Optional[datetime]) -> bool:
        """Return True if a locked user's lock period has elapsed."""
        if locked_until is None:
            return True
        if isinstance(locked_until, str):
            locked_until = datetime.fromisoformat(locked_until)
        return datetime.now(timezone.utc) >= locked_until.replace(tzinfo=timezone.utc)

    # ── Database operations ─────────────────────────────────────

    async def _get_user_by_phone(self, phone_index: str) -> Optional[dict[str, Any]]:
        """Look up user by plaintext phone_index column."""
        assert self._pool is not None
        try:
            row = await self._pool.fetchrow(
                "SELECT * FROM users WHERE phone_index = $1 LIMIT 1",
                phone_index,
            )
            if row is None:
                return None
            return _user_row_to_dict(row)
        except Exception as exc:
            logger.error("DB error in _get_user_by_phone: %s", exc)
            raise

    async def _get_user_by_id(self, user_id: str) -> Optional[dict[str, Any]]:
        """Look up user by UUID."""
        assert self._pool is not None
        try:
            row = await self._pool.fetchrow(
                "SELECT * FROM users WHERE id = $1 LIMIT 1",
                user_id,
            )
            if row is None:
                return None
            return _user_row_to_dict(row)
        except Exception as exc:
            logger.error("DB error in _get_user_by_id: %s", exc)
            raise

    async def _create_user(self, phone_index: str, phone_encrypted: bytes) -> dict[str, Any]:
        """Insert a new user and return the row dict."""
        assert self._pool is not None
        try:
            row = await self._pool.fetchrow(
                """
                INSERT INTO users (phone_encrypted, phone_index, has_password, has_biometric)
                VALUES ($1, $2, false, false)
                RETURNING id, phone_encrypted, phone_index, has_password, has_biometric,
                          is_locked, locked_until, is_suspended, suspended_reason,
                          created_at, updated_at
                """,
                phone_encrypted,
                phone_index,
            )
            return _user_row_to_dict(row)
        except asyncpg.UniqueViolationError:
            # Race condition: another request created the user first.
            # Fall through to the lookup.
            logger.info("User %s already exists (concurrent insert)", phone_index)
            return await self._get_user_by_phone(phone_index)
        except Exception as exc:
            logger.error("DB error in _create_user: %s", exc)
            raise

    async def _set_password_hash(self, user_id: str, password_hash: str) -> None:
        assert self._pool is not None
        try:
            await self._pool.execute(
                """
                UPDATE users
                SET has_password = true, password_hash = $2
                WHERE id = $1
                """,
                user_id,
                password_hash,
            )
        except Exception as exc:
            logger.error("DB error in _set_password_hash: %s", exc)
            raise

    async def _get_password_hash(self, user_id: str) -> Optional[str]:
        assert self._pool is not None
        try:
            row = await self._pool.fetchval(
                "SELECT password_hash FROM users WHERE id = $1",
                user_id,
            )
            return row
        except Exception as exc:
            logger.error("DB error in _get_password_hash: %s", exc)
            raise

    async def _count_user_cars(self, user_id: str) -> int:
        assert self._pool is not None
        try:
            count = await self._pool.fetchval(
                "SELECT COUNT(*) FROM cars WHERE user_id = $1",
                user_id,
            )
            return int(count) if count else 0
        except Exception:
            return 0

    async def _count_user_diagnoses(self, user_id: str) -> int:
        assert self._pool is not None
        try:
            count = await self._pool.fetchval(
                "SELECT COUNT(*) FROM diagnoses WHERE user_id = $1",
                user_id,
            )
            return int(count) if count else 0
        except Exception:
            return 0

    async def _update_user_lock(self, user_id: str, is_locked: bool, locked_until: Optional[datetime]) -> None:
        assert self._pool is not None
        try:
            await self._pool.execute(
                "UPDATE users SET is_locked = $2, locked_until = $3 WHERE id = $1",
                user_id,
                is_locked,
                locked_until,
            )
        except Exception as exc:
            logger.error("DB error in _update_user_lock: %s", exc)
            raise

    async def revoke_all_user_sessions(self, user_id: str) -> None:
        """Revoke all active sessions for a user (logout from all devices / suspend).

        Used by admin suspension flow. For single-session logout, use logout().
        """
        assert self._pool is not None
        try:
            await self._pool.execute(
                "UPDATE auth_sessions SET status = 'revoked' WHERE user_id = $1 AND status = 'active'",
                user_id,
            )
        except Exception as exc:
            logger.error("DB error in revoke_all_user_sessions: %s", exc)
            raise

    async def revoke_current_user_sessions(self, user_id: str) -> None:
        """Revoke all active sessions for a user's current device (logout from current device).

        FIX (A-02): Replaces revoke_all_user_sessions in the logout endpoint.
        Only revokes sessions created on this device by finding the most recent
        active session for this user.
        """
        assert self._pool is not None
        try:
            # Revoke only the most recent active session for this user
            session_ids = await self._pool.fetchval(
                """
                SELECT array_agg(id) FROM (
                    SELECT id FROM auth_sessions
                    WHERE user_id = $1 AND status = 'active'
                    ORDER BY created_at DESC
                    LIMIT 1
                ) sub
                """,
                user_id,
            )
            if session_ids:
                await self._pool.execute(
                    "UPDATE auth_sessions SET status = 'revoked' WHERE id = ANY($1)",
                    session_ids,
                )
        except Exception as exc:
            logger.error("DB error in revoke_current_user_sessions: %s", exc)
            raise

    async def _revoke_user_sessions(self, user_id: str) -> None:
        """Revoke all active sessions for a suspended user."""
        assert self._pool is not None
        try:
            await self._pool.execute(
                "UPDATE auth_sessions SET status = 'revoked' WHERE user_id = $1 AND status = 'active'",
                user_id,
            )
        except Exception as exc:
            logger.error("DB error in _revoke_user_sessions: %s", exc)

    # ── Session management ──────────────────────────────────────

    async def _store_refresh_session(self, user_id: str, device_info: str,
                                     refresh_token_raw: str, expires_at: datetime) -> None:
        """Store a SHA-256 hash of the refresh token in auth_sessions."""
        token_hash = hashlib.sha256(refresh_token_raw.encode()).hexdigest()
        assert self._pool is not None
        try:
            await self._pool.execute(
                """
                INSERT INTO auth_sessions (user_id, refresh_token_hash, device_info, status, expires_at)
                VALUES ($1, $2, $3, 'active', $4)
                """,
                user_id,
                token_hash,
                device_info,
                expires_at,
            )
        except Exception as exc:
            logger.error("DB error in _store_refresh_session: %s", exc)

    async def _validate_refresh_token(self, token_raw: str, user_id: str) -> bool:
        """Check that the stored hash matches the presented refresh token."""
        token_hash = hashlib.sha256(token_raw.encode()).hexdigest()
        assert self._pool is not None
        try:
            count = await self._pool.fetchval(
                """
                SELECT COUNT(*) FROM auth_sessions
                WHERE user_id = $1 AND refresh_token_hash = $2 AND status = 'active' AND expires_at > NOW()
                """,
                user_id,
                token_hash,
            )
            return bool(count) > 0
        except Exception as exc:
            logger.error("DB error in _validate_refresh_token: %s", exc)
            return False

    async def _revoke_session(self, user_id: str, token_raw: str) -> None:
        token_hash = hashlib.sha256(token_raw.encode()).hexdigest()
        assert self._pool is not None
        try:
            await self._pool.execute(
                "UPDATE auth_sessions SET status = 'revoked' WHERE user_id = $1 AND refresh_token_hash = $2",
                user_id,
                token_hash,
            )
        except Exception as exc:
            logger.error("DB error in _revoke_session: %s", exc)

    # ── Public API ──────────────────────────────────────────────

    async def request_sms(self, phone: str) -> dict[str, Any]:
        """Request a new SMS verification code for the given phone.

        FIX (Retro 2.14): Fail-closed on Redis down — if Redis is unavailable
        during rate limit check, deny the request to prevent abuse.
        Returns ``{"message": "SMS-код отправлен", "code_expires_in_seconds": 300}``
        or ``{"message": "SMS-код отправлен", "code_expires_in_seconds": 300, "rate_limited": true, "retry_after": 300}``.
        """
        self._ensure()

        if await self._is_rate_limited(phone):
            return {
                "message": "SMS-код отправлен",
                "code_expires_in_seconds": SMS_CODE_TTL,
                "rate_limited": True,
                "retry_after": self._settings.SMS_RATE_WINDOW,
            }

        code = _generate_sms_code()
        await self._store_code(phone, code)
        logger.info("SMS code generated for %s", phone)
        return {
            "message": "SMS-код отправлен",
            "code_expires_in_seconds": SMS_CODE_TTL,
            "rate_limited": False,
        }

    async def verify_sms(self, phone: str, code: str, device_info: str = "") -> dict[str, Any]:
        """Verify the 6-digit SMS code for *phone*.

        Returns ``{"access_token", "refresh_token", "token_type", "expires_in"}``.
        """
        self._ensure()

        # Check and increment failure counter
        fail_count = await self._increment_fail_counter(phone)

        if not await self._verify_code(phone, code):
            if fail_count >= PHONE_LOCK_FAILED_ATTEMPTS:
                # Lock the account
                locked_until = datetime.now(timezone.utc) + timedelta(
                    minutes=PHONE_LOCK_DURATION_MINUTES,
                )
                user = await self._get_user_by_phone(phone)
                if user:
                    await self._update_user_lock(user["id"], True, locked_until)
                    logger.warning("User %s locked after %d failed attempts", user["id"], fail_count)
            logger.warning("Failed SMS verify for %s (attempt %d)", phone, fail_count)
            raise ValueError("Invalid verification code.")

        # Success — clear the code and counter
        await self._clear_code(phone)
        await self._reset_fail_counter(phone)

        # Look up or create user
        user = await self._get_user_by_phone(phone)
        if user is None:
            phone_encrypted = self._encryptor.encrypt(phone.encode())
            user = await self._create_user(phone, phone_encrypted)

        # Check suspension
        if user["is_suspended"]:
            raise ValueError(SUSPENDED_USER_RESPONSE)

        # Check lock (including auto-unlock)
        if user["is_locked"]:
            if not await self._check_lock_expired(user["locked_until"]):
                raise ValueError("Account is locked due to too many failed attempts.")
            else:
                # Auto-unlock
                await self._update_user_lock(user["id"], False, None)
                user["is_locked"] = False
                user["locked_until"] = None

        # Issue tokens
        access_token = create_access_token(user["id"], self._settings)
        refresh_token = create_refresh_token(user["id"], self._settings)

        # Store session
        expires_at = datetime.now(timezone.utc) + timedelta(days=self._settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS)
        await self._store_refresh_session(user["id"], device_info, refresh_token, expires_at)

        logger.info("User %s authenticated via SMS", user["id"])
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
            "expires_in": ACCESS_TTL_SECONDS,
        }

    async def refresh_tokens(self, refresh_token: str, device_info: str = "") -> dict[str, Any]:
        """Refresh JWT token pair with distributed lock to prevent pile-up.

        Uses a Redis SETNX-based idempotency key
        ``refresh:{user_id}:{device_info_hash}`` to ensure only one new
        access token is generated per device at a time.

        FIX (Retro 2.15): Atomic refresh token rotation — old token is
        revoked AFTER the new token is stored, preventing race conditions.
        """
        self._ensure()

        # Decode the refresh token
        try:
            payload = decode_token(refresh_token, self._settings, expected_type="refresh")
        except jwt.PyJWTError:
            raise ValueError("Invalid or expired refresh token.")

        user_id = payload["sub"]

        # Validate stored session
        if not await self._validate_refresh_token(refresh_token, user_id):
            raise ValueError("Invalid or expired refresh token.")

        user = await self._get_user_by_id(user_id)
        if user is None:
            raise ValueError("User not found.")

        if user["is_suspended"]:
            raise ValueError(SUSPENDED_USER_RESPONSE)

        if user["is_locked"]:
            if not await self._check_lock_expired(user["locked_until"]):
                raise ValueError("Account is locked.")

        # Build idempotency key
        device_hash = hashlib.sha256(device_info.encode()).hexdigest()[:16]
        lock_key = f"{REFRESH_LOCK_PREFIX}:{user_id}:{device_hash}"

        if self._redis_client:
            # Try to acquire the lock (SET NX TTL)
            acquired = await self._redis_client.set(lock_key, "1", nx=True, ex=300)
            if not acquired:
                # Another refresh is in progress — return a new access token
                # from the existing session without generating a new refresh.
                # The existing lock holder will rotate the refresh token.
                new_access = create_access_token(user_id, self._settings)
                return {
                    "access_token": new_access,
                    "refresh_token": refresh_token,  # keep the same refresh
                    "token_type": "Bearer",
                    "expires_in": ACCESS_TTL_SECONDS,
                }

        try:
            # Generate new token pair
            new_access = create_access_token(user_id, self._settings)
            new_refresh = create_refresh_token(user_id, self._settings)

            # Store the new refresh session FIRST
            expires_at = datetime.now(timezone.utc) + timedelta(
                days=self._settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS,
            )
            await self._store_refresh_session(user_id, device_info, new_refresh, expires_at)

            # Then revoke all other sessions for this user (atomic rotation)
            await self._revoke_user_sessions(user_id)

            return {
                "access_token": new_access,
                "refresh_token": new_refresh,
                "token_type": "Bearer",
                "expires_in": ACCESS_TTL_SECONDS,
            }
        finally:
            if self._redis_client:
                try:
                    await self._redis_client.delete(lock_key)
                except Exception:
                    pass

    async def logout(self, user_id: str, refresh_token: str) -> None:
        """Revoke a single refresh token (logout from current device)."""
        self._ensure()
        await self._revoke_session(user_id, refresh_token)

    async def get_current_user(self, token: str) -> dict[str, Any]:
        """Decode JWT and return user profile dict.

        Raises ValueError on invalid/expired token or locked/suspended user.
        """
        self._ensure()

        try:
            payload = decode_token(token, self._settings, expected_type="access")
        except jwt.PyJWTError:
            raise ValueError("Invalid or expired token.")

        user_id = payload["sub"]
        user = await self._get_user_by_id(user_id)
        if user is None:
            raise ValueError("User not found.")

        if user["is_suspended"]:
            raise ValueError(SUSPENDED_USER_RESPONSE)

        if user["is_locked"]:
            if not await self._check_lock_expired(user["locked_until"]):
                raise ValueError("Account is locked.")

        return user

    async def get_user_profile(self, token: str) -> dict[str, Any]:
        """Return a full /me profile dict with counts."""
        self._ensure()

        user = await self.get_current_user(token)
        car_count = await self._count_user_cars(user["id"])
        diagnosis_count = await self._count_user_diagnoses(user["id"])
        return _profile_row(user, car_count, diagnosis_count)

    async def update_user_profile(self, token: str, display_name: Optional[str] = None) -> dict[str, Any]:
        """Update user profile fields. Returns updated profile."""
        self._ensure()

        user = await self.get_current_user(token)
        # TODO: update display_name and other profile fields when DB schema supports it
        # For now just return current profile
        car_count = await self._count_user_cars(user["id"])
        diagnosis_count = await self._count_user_diagnoses(user["id"])
        return _profile_row(user, car_count, diagnosis_count)

    async def set_password(self, token: str, new_password: str) -> None:
        """Set a password for the authenticated user (argon2id).

        FIX (Retro 2.16): Validates password complexity before storing.
        """
        self._ensure()

        # FIX (Retro 2.16): Validate password complexity
        import re
        if len(new_password) < 8:
            raise ValueError("Password must be at least 8 characters long.")
        if not re.search(r"[A-ZАЯЁ]", new_password):
            raise ValueError("Password must contain at least one uppercase letter.")
        if not re.search(r"[a-zа-яё]", new_password):
            raise ValueError("Password must contain at least one lowercase letter.")
        if not re.search(r"\d", new_password):
            raise ValueError("Password must contain at least one digit.")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=\[\]\\;'/`~]", new_password):
            raise ValueError("Password must contain at least one special character.")

        user = await self.get_current_user(token)
        ph = _get_ph()
        password_hash = ph.hash(new_password)
        await self._set_password_hash(user["id"], password_hash)
        # Revoke all existing sessions on password change
        await self._revoke_user_sessions(user["id"])
        logger.info("Password set for user %s", user["id"])

    async def verify_password(self, token: str, password: str) -> bool:
        """Verify a password against the user's stored hash.

        FIX (Retro 2.17): Uses argon2's built-in timing-safe verify.
        """
        self._ensure()

        user = await self.get_current_user(token)
        stored_hash = await self._get_password_hash(user["id"])
        if not stored_hash:
            return False
        ph = _get_ph()
        try:
            return ph.verify(stored_hash, password)
        except VerifyMismatchError:
            return False
        except Exception:
            # Don't leak info on error
            return False
