"""Login use case - verify credentials, issue JWT."""
from __future__ import annotations

from crescendo.adapters.outbound.user_repository.postgres_user_store import PostgresUserStore
from crescendo.application.auth.hash import BcryptPasswordHasher
from crescendo.application.auth.jwt_service import JwtService
from crescendo.domain.models.user import User


class InvalidCredentialsError(Exception):
    pass


class LoginUseCase:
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

    async def execute(self, *, email: str, password: str) -> tuple[User, str]:
        user = await self._repo.get_by_email(email)
        if user is None or not self._hasher.verify(password, user.password_hash):
            raise InvalidCredentialsError()
        token = self._jwt.issue(user_id=user.id, email=user.email)
        return user, token
