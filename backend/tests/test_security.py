"""
Unit tests for password hashing and JWT helpers
"""

import time

import jwt

from app.config import settings
from app.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    needs_rehash,
    verify_password,
)


def test_hash_is_not_plaintext_and_is_salted():
    h1 = hash_password("s3cret-password")
    h2 = hash_password("s3cret-password")
    assert "s3cret-password" not in h1
    assert h1.startswith("$argon2id$")
    assert h1 != h2  # random salt per hash


def test_verify_password():
    h = hash_password("s3cret-password")
    assert verify_password("s3cret-password", h)
    assert not verify_password("wrong-password", h)


def test_verify_password_handles_missing_or_garbage_hash():
    assert not verify_password("anything", None)
    assert not verify_password("anything", "not-a-real-hash")


def test_fresh_hash_does_not_need_rehash():
    assert not needs_rehash(hash_password("s3cret-password"))


def test_token_round_trip():
    assert decode_access_token(create_access_token(42)) == 42


def test_expired_token_is_rejected():
    token = jwt.encode(
        {"sub": "1", "iat": int(time.time()) - 120, "exp": int(time.time()) - 60},
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    assert decode_access_token(token) is None


def test_token_signed_with_other_key_is_rejected():
    now = int(time.time())
    token = jwt.encode({"sub": "1", "iat": now, "exp": now + 60}, "x" * 64, algorithm="HS256")
    assert decode_access_token(token) is None


def test_unsigned_alg_none_token_is_rejected():
    now = int(time.time())
    token = jwt.encode({"sub": "1", "iat": now, "exp": now + 60}, None, algorithm="none")
    assert decode_access_token(token) is None


def test_token_missing_required_claims_is_rejected():
    token = jwt.encode({"sub": "1"}, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    assert decode_access_token(token) is None


def test_garbage_token_is_rejected():
    assert decode_access_token("not.a.token") is None
