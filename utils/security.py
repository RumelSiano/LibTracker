"""
Security utilities for LibTracker.

Provides centralized password hashing and authentication helpers.
Previously these were duplicated across models/user_model.py and
models/auth_model.py, violating the DRY principle and placing
security logic in the data layer.
"""

import hashlib


def hash_password(password: str) -> str:
    """Hash a password using SHA-256.

    Args:
        password: The plain-text password to hash.

    Returns:
        The hexadecimal digest of the SHA-256 hash.
    """
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(plain_password: str, stored_hash: str) -> bool:
    """Verify a plain-text password against a stored hash.

    Also supports legacy plain-text comparison for migration scenarios.

    Args:
        plain_password: The plain-text password to check.
        stored_hash: The stored hash (or plain-text) to compare against.

    Returns:
        True if the password matches, False otherwise.
    """
    # Compare against hashed version
    if hash_password(plain_password) == stored_hash:
        return True
    # Legacy: direct plain-text comparison (for migration)
    if plain_password == stored_hash:
        return True
    return False

