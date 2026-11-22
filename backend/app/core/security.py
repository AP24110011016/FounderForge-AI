"""Cryptographic Security, Password Hashing, and JWT Management for FounderForge AI 2.0.

Provides:
- PBKDF2-HMAC-SHA256 password hashing with 310,000 iterations (OWASP / NIST SP 800-132)
- Constant-time password verification with backward compatibility for legacy hashes
- Dummy password verification to eliminate timing enumeration attacks
- Password strength validation (length, character classes, DoS prevention)
- JWT access token generation and strict verification (HS256 algorithm enforcement)
- In-memory token revocation registry for instant logout invalidation
"""
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import logging
import os
import re
import threading
from typing import Any, Optional
import uuid

import jwt

from app.core.config import settings

logger = logging.getLogger("founderforge.security")

# Recommended iteration count for PBKDF2-HMAC-SHA256
PBKDF2_ITERATIONS = 310_000
LEGACY_ITERATIONS = 200_000
SALT_BYTES = 16


# ---------------------------------------------------------------------------
# Password Strength & Validation
# ---------------------------------------------------------------------------
def validate_password_strength(password: str) -> tuple[bool, str]:
    """Validates password strength according to production security guidelines.

    Requirements:
    - Minimum 8 characters
    - Maximum 128 characters (guards against computational DoS on hashing)
    - At least one letter (a-z or A-Z)
    - At least one numeric digit or special character
    """
    if not password or not isinstance(password, str):
        return False, "Password cannot be empty."

    if len(password) < 8:
        return False, "Password must be at least 8 characters long."

    if len(password) > 128:
        return False, "Password cannot exceed 128 characters."

    has_letter = bool(re.search(r"[a-zA-Z]", password))
    has_digit_or_special = bool(re.search(r"[0-9!@#$%^&*()_+\-=\[\]{};':\",.<>/?\\|`~]", password))

    if not has_letter or not has_digit_or_special:
        return False, "Password must contain at least one letter and at least one number or special character."

    return True, ""


# ---------------------------------------------------------------------------
# Password Hashing & Verification
# ---------------------------------------------------------------------------
def hash_password(password: str) -> str:
    """Generates a salted PBKDF2-HMAC-SHA256 password hash.

    Format: pbkdf2_sha256$<iterations>$<salt_hex>$<digest_hex>
    """
    salt = os.urandom(SALT_BYTES)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Verifies a plaintext password against a stored hash using constant-time comparison.

    Supports both current formatted hashes and legacy 2-part hashes for backward compatibility.
    """
    if not stored or not password:
        return False

    try:
        parts = stored.split("$")
        if len(parts) == 4 and parts[0] == "pbkdf2_sha256":
            # Modern format: pbkdf2_sha256$<iterations>$<salt_hex>$<digest_hex>
            iterations = int(parts[1])
            salt = bytes.fromhex(parts[2])
            expected_digest = parts[3]
            digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
            return hmac.compare_digest(digest.hex(), expected_digest)
        elif len(parts) == 2:
            # Legacy format: <salt_hex>$<digest_hex> (200,000 iterations)
            salt = bytes.fromhex(parts[0])
            expected_digest = parts[1]
            digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, LEGACY_ITERATIONS)
            return hmac.compare_digest(digest.hex(), expected_digest)
        return False
    except Exception as e:
        logger.warning(f"Error during password verification: {e}")
        return False


def dummy_verify_password(password: str) -> None:
    """Performs dummy hashing to prevent timing enumeration attacks when user does not exist."""
    dummy_salt = b"founderforgedummy"
    hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), dummy_salt, PBKDF2_ITERATIONS)


# ---------------------------------------------------------------------------
# Token Revocation Registry
# ---------------------------------------------------------------------------
class TokenRevocationRegistry:
    """In-memory registry of revoked JWT identifiers (jti).

    Allows immediate invalidation of access tokens upon logout.
    """

    def __init__(self):
        self._revoked_jtis: dict[str, float] = {}
        self._lock = threading.Lock()

    def revoke(self, jti: str, exp_timestamp: float) -> None:
        """Records a jti as revoked until its original expiration timestamp."""
        with self._lock:
            self._cleanup()
            self._revoked_jtis[jti] = exp_timestamp

    def is_revoked(self, jti: str) -> bool:
        """Returns True if the jti is registered as revoked."""
        with self._lock:
            if jti in self._revoked_jtis:
                # If past expiration, it can be pruned
                if datetime.now(timezone.utc).timestamp() > self._revoked_jtis[jti]:
                    del self._revoked_jtis[jti]
                    return True
                return True
            return False

    def _cleanup(self) -> None:
        """Removes expired entries from the registry."""
        now = datetime.now(timezone.utc).timestamp()
        expired = [jti for jti, exp in self._revoked_jtis.items() if exp < now]
        for jti in expired:
            del self._revoked_jtis[jti]


token_revocation_registry = TokenRevocationRegistry()


# ---------------------------------------------------------------------------
# JWT Token Generation & Verification
# ---------------------------------------------------------------------------
def create_token(
    user_id: int,
    email: str = "",
    is_admin: bool = False,
    minutes: Optional[int] = None,
) -> str:
    """Generates a cryptographically signed JWT access token.

    Encodes standard subject, expiration, issuance time, unique JWT ID, and role claim.
    """
    now = datetime.now(timezone.utc)
    duration_min = minutes if minutes is not None else settings.TOKEN_MINUTES
    exp = now + timedelta(minutes=duration_min)
    jti = str(uuid.uuid4())

    payload = {
        "sub": str(user_id),
        "email": email,
        "is_admin": is_admin,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
        "jti": jti,
    }

    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token_payload(token: str) -> Optional[dict[str, Any]]:
    """Decodes and validates a JWT token, verifying signature, expiration, algorithm, and revocation.

    Returns the payload dictionary or None if invalid/expired/revoked.
    """
    try:
        # Strictly enforce configured algorithm to prevent algorithm confusion attacks (e.g. none)
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"require": ["sub", "exp", "iat"]},
        )

        # Check if token type is valid access token
        if payload.get("type") not in ("access", None):
            return None

        # Check if token has been revoked
        jti = payload.get("jti")
        if jti and token_revocation_registry.is_revoked(jti):
            logger.info(f"Rejected revoked access token (jti: {jti})")
            return None

        return payload
    except jwt.ExpiredSignatureError:
        logger.debug("Access token signature expired.")
        return None
    except jwt.InvalidTokenError as e:
        logger.debug(f"Invalid access token: {e}")
        return None
    except Exception as e:
        logger.warning(f"Unexpected error decoding token: {e}")
        return None


def decode_token(token: str) -> Optional[int]:
    """Retrieves user_id from token.

    Preserves exact legacy signature for backward compatibility across existing services and tests.
    """
    payload = decode_token_payload(token)
    if payload and "sub" in payload:
        try:
            return int(payload["sub"])
        except (ValueError, TypeError):
            return None
    return None


def revoke_token(token: str) -> bool:
    """Revokes an access token so it cannot be used again before natural expiration."""
    try:
        # Decode without verifying expiration to allow revoking near-expired tokens
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"verify_exp": False},
        )
        jti = payload.get("jti")
        exp = float(payload.get("exp", datetime.now(timezone.utc).timestamp() + 3600))
        if jti:
            token_revocation_registry.revoke(jti, exp)
            return True
    except Exception as e:
        logger.warning(f"Could not revoke token: {e}")
    return False
