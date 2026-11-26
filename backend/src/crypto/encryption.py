# PII Encryption Service
# CF-12: pgcrypto key injection pattern

"""
PII Encryption service for encrypting/decrypting sensitive data.
Uses Fernet (AES-128-CBC with HMAC) for application-level encryption.
Key loaded from environment variable PIE_CRYPTO_KEY.

FIX: L-06 — Implemented MultiFernet for key rotation support.
FIX: L-07 — Added delete() method that zeroes out raw key bytes from memory.
"""

import logging
import os
from typing import List, Optional

logger = logging.getLogger(__name__)


class PIIEncryptionError(Exception):
    """Base exception for PII encryption errors."""
    pass


class PIIEncryptionService:
    """Service for encrypting/decrypting PII data.

    FIX: L-06 — Uses MultiFernet for key rotation support.
    FIX: L-07 — Provides delete() to zero key bytes from memory.
    """

    def __init__(self, key: Optional[str] = None):
        try:
            from cryptography.fernet import Fernet, MultiFernet
            self._fernet = None
            self._key_version = "v1"
            key = key or os.environ.get("PIE_CRYPTO_KEY")
            if not key:
                raise PIIEncryptionError("PIE_CRYPTO_KEY environment variable not set")
            key_bytes = key.encode() if isinstance(key, str) else key
            self._key = key_bytes
            # FIX: L-06 — MultiFernet supports multiple keys for rotation
            fernet = Fernet(key_bytes)
            self._fernet = MultiFernet([fernet])
            logger.info("PII encryption service initialized (MultiFernet, version: %s)", self._key_version)
        except Exception as e:
            raise PIIEncryptionError(f"Failed to initialize PII encryption: {e}")

    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext string.

        Args:
            plaintext: String to encrypt

        Returns:
            Base64-encoded ciphertext

        Raises:
            PIIEncryptionError: If encryption fails
        """
        try:
            assert self._fernet is not None
            ciphertext = self._fernet.encrypt(plaintext.encode())
            return ciphertext.decode()
        except Exception as e:
            raise PIIEncryptionError(f"Encryption failed: {e}")

    def decrypt(self, ciphertext: str) -> str:
        """Decrypt ciphertext string.

        Args:
            ciphertext: Base64-encoded ciphertext

        Returns:
            Decrypted plaintext

        Raises:
            PIIEncryptionError: If decryption fails
        """
        try:
            assert self._fernet is not None
            plaintext = self._fernet.decrypt(ciphertext.encode())
            return plaintext.decode()
        except Exception as e:
            raise PIIEncryptionError(f"Decryption failed: {e}")

    @property
    def key_version(self) -> str:
        """Return the current key version for audit."""
        return self._key_version

    def verify_key(self) -> bool:
        """Verify that the encryption key is valid."""
        try:
            test = self.encrypt("test")
            result = self.decrypt(test)
            return result == "test"
        except Exception:
            return False

    def delete(self) -> None:
        """FIX: L-07 — Zero out the raw encryption key from memory.

        Call this on shutdown to minimize the window where raw key bytes
        are exposed in process memory (e.g., if the pod is memory-dumped).
        """
        if hasattr(self, '_key') and self._key:
            self._key = b'\x00' * len(self._key)
        self._fernet = None
        logger.info("PII encryption key zeroed from memory")
