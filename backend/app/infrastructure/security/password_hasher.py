"""Infrastructure Layer — password hashing.

Uses the `bcrypt` library directly rather than via passlib's CryptContext:
passlib 1.7.x's bcrypt backend runs a self-test (`detect_wrap_bug`) against
newer bcrypt (4.x/5.x) releases that raises `ValueError: password cannot be
longer than 72 bytes` even for short passwords, a known passlib/bcrypt
compatibility break. Calling bcrypt directly sidesteps that broken shim
entirely -- this is a real bug found and fixed during Phase 8 validation.
"""
from __future__ import annotations
import bcrypt


def hash_password(plain_password: str) -> str:
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
