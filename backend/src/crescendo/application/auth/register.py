"""Register use case - create user with hashed password, issue JWT."""
from __future__ import annotations

import uuid

from crescendo.application.auth.hash import BcryptPasswordHasher
from crescendo.application.auth.jwt_service import JwtService
from crescendo.adapters.outbound.user_repository.postgres_user_store import PostgresUserStore
from crescendo.domain.models import now_utc
from crescendo.domain.models.user import User


class EmailAlreadyRegisteredError(Exception):
    pass


class RegisterUseCase:
    def __init__(
        self,
        *,
        user_repo: PostgresUserStore,
        hasher: BcryptPasswordHasher,
        jwt: JwtService,
    ) -> None:
        self._repo = user_repo
        self._hasher = hasher
        self._jwt = jwt

    async def execute(self, *, username: str, email: str, password: str) -> tuple[User, str]:
        if await self._repo.get_by_email(email):
            raise EmailAlreadyRegisteredError(email)
        user = User(
            id=str(uuid.uuid4()),
            email=email,
            username=username,
            password_hash=self._hasher.hash(password),
            created_at=now_utc(),
        )
        await self._repo.save(user)
        token = self._jwt.issue(user_id=user.id, email=user.email)
        return user, token
