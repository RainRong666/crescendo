"""Postgres user store - CRUD for users table."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from crescendo.adapters.outbound.job_repository.orm import UserRow
from crescendo.adapters.outbound.job_repository.postgres_store import normalize_dsn
from crescendo.domain.models.user import User


class PostgresUserStore:
    def __init__(self, dsn: str) -> None:
        self._engine = create_async_engine(
            normalize_dsn(dsn), pool_pre_ping=True, pool_size=5, max_overflow=5
        )
        self._session = async_sessionmaker(self._engine, expire_on_commit=False)

    async def save(self, user: User) -> None:
        async with self._session() as session, session.begin():
            session.add(
                UserRow(
                    id=user.id,
                    email=user.email,
                    username=user.username,
                    password_hash=user.password_hash,
                    created_at=user.created_at,
                    updated_at=user.created_at,
                )
            )

    async def get_by_email(self, email: str) -> User | None:
        async with self._session() as session:
            res = await session.execute(select(UserRow).where(UserRow.email == email))
            row = res.scalar_one_or_none()
            return self._to_domain(row) if row else None

    async def get_by_id(self, user_id: str) -> User | None:
        async with self._session() as session:
            row = await session.get(UserRow, user_id)
            return self._to_domain(row) if row else None

    async def list_all_ids(self) -> list[str]:
        async with self._session() as session:
            res = await session.execute(select(UserRow.id))
            return [pid for (pid,) in res.all()]

    @staticmethod
    def _to_domain(row: UserRow) -> User:
        return User(
            id=row.id,
            email=row.email,
            username=row.username,
            password_hash=row.password_hash,
            created_at=row.created_at,
        )
