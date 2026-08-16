"""JWT issue/verify - HS256 via PyJWT."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import jwt


class JwtService:
    def __init__(self, *, secret: str, algorithm: str, expire_minutes: int) -> None:
        self._secret = secret
        self._algorithm = algorithm
        self._expire_minutes = expire_minutes

    def issue(self, *, user_id: str, email: str) -> str:
        now = datetime.now(timezone.utc)
        payload = {
            "sub": user_id,
            "email": email,
            "iat": now,
            "exp": now + timedelta(minutes=self._expire_minutes),
        }
        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def verify(self, token: str) -> str:
        """Return user_id (sub) or raise jwt.PyJWTError."""
        payload = jwt.decode(token, self._secret, algorithms=[self._algorithm])
        return payload["sub"]
