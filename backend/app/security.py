"""
Password hashing utilities (Argon2id)
"""

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

_hasher = PasswordHasher()

# Used when the username doesn't exist, so a failed login takes the same time
# whether or not the account exists.
_DUMMY_HASH = _hasher.hash("dummy-password-for-timing")


def hash_password(password: str) -> str:
    """Hash a plaintext password."""
    return _hasher.hash(password)


def verify_password(password: str, hashed_password: str | None) -> bool:
    """Check a plaintext password against a stored hash."""
    try:
        return _hasher.verify(hashed_password or _DUMMY_HASH, password) and hashed_password is not None
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def needs_rehash(hashed_password: str) -> bool:
    """True if the hash was made with outdated parameters and should be upgraded."""
    return _hasher.check_needs_rehash(hashed_password)
