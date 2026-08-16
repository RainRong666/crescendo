"""Password hashing - bcrypt (direct, no passlib wrapper).

passlib 1.7.4 is incompatible with bcrypt >= 4.0 (missing __about__);
using bcrypt directly avoids the version conflict entirely.
"""
from __future__ import annotations

import bcrypt

# bcrypt has a hard 72-byte limit on password input.
# The DTO enforces max_length=72 *characters*, but multi-byte UTF-8
# could exceed 72 *bytes* — truncate defensively.
_MAX_PASSWORD_BYTES = 72


def _truncate(password: str) -> bytes:
    encoded = password.encode("utf-8")
    return encoded[:_MAX_PASSWORD_BYTES]


class BcryptPasswordHasher:
    def hash(self, password: str) -> str:
        return bcrypt.hashpw(_truncate(password), bcrypt.gensalt()).decode("utf-8")

    def verify(self, password: str, password_hash: str) -> bool:
        try:
            return bcrypt.checkpw(_truncate(password), password_hash.encode("utf-8"))
        except (ValueError, TypeError):
            return False
