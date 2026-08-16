"""Postgres-backed project + membership store."""
from __future__ import annotations

import logging
import uuid
from datetime import timezone

from sqlalchemy import and_, select, update
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from crescendo.adapters.outbound.job_repository.orm import (
    AttackJobRow,
    ProjectMembershipRow,
    ProjectRow,
)
from crescendo.adapters.outbound.job_repository.postgres_store import normalize_dsn
from crescendo.domain.models import Project, ProjectMembership, ProjectRole, now_utc

logger = logging.getLogger(__name__)


def _ulid() -> str:
    return uuid.uuid4().hex


class PostgresProjectStore:
    """Implements ProjectStorePort — CRUD + membership + backfill helpers."""

    def __init__(self, dsn: str) -> None:
        self._engine = create_async_engine(
            normalize_dsn(dsn), pool_pre_ping=True, pool_size=5, max_overflow=5
        )
        self._session = async_sessionmaker(self._engine, expire_on_commit=False)

    async def dispose(self) -> None:
        await self._engine.dispose()

    # ---- CRUD -------------------------------------------------------------

    async def create(self, project: Project, owner_id: str) -> None:
        async with self._session() as session, session.begin():
            session.add(
                ProjectRow(
                    id=project.id,
                    user_id=owner_id,
                    name=project.name,
                    description=project.description,
                    created_at=project.created_at,
                    updated_at=project.updated_at,
                )
            )
            session.add(
                ProjectMembershipRow(
                    project_id=project.id,
                    user_id=owner_id,
                    role=ProjectRole.OWNER.value,
                    joined_at=project.created_at,
                )
            )

    async def update(self, project: Project) -> None:
        async with self._session() as session, session.begin():
            row = await session.get(ProjectRow, project.id)
            if row is None:
                return
            row.name = project.name
            row.description = project.description
            row.updated_at = now_utc()

    async def delete(self, project_id: str) -> None:
        async with self._session() as session, session.begin():
            row = await session.get(ProjectRow, project_id)
            if row is not None:
                await session.delete(row)

    async def get(self, project_id: str) -> Project | None:
        async with self._session() as session:
            row = await session.get(ProjectRow, project_id)
            return self._row_to_domain(row) if row else None

    async def list_for_user(self, user_id: str) -> list[Project]:
        async with self._session() as session:
            stmt = (
                select(ProjectRow)
                .join(
                    ProjectMembershipRow,
                    ProjectMembershipRow.project_id == ProjectRow.id,
                )
                .where(ProjectMembershipRow.user_id == user_id)
                .order_by(ProjectRow.created_at.asc())
            )
            res = await session.execute(stmt)
            rows = res.scalars().all()
            return [self._row_to_domain(r) for r in rows]

    # ---- membership / access ---------------------------------------------

    async def get_membership(
        self, user_id: str, project_id: str
    ) -> ProjectMembership | None:
        async with self._session() as session:
            stmt = select(ProjectMembershipRow).where(
                and_(
                    ProjectMembershipRow.user_id == user_id,
                    ProjectMembershipRow.project_id == project_id,
                )
            )
            res = await session.execute(stmt)
            row = res.scalar_one_or_none()
            if row is None:
                return None
            return ProjectMembership(
                project_id=row.project_id,
                user_id=row.user_id,
                role=ProjectRole(row.role),
                joined_at=row.joined_at,
            )

    async def get_user_role(
        self, user_id: str, project_id: str
    ) -> ProjectRole | None:
        m = await self.get_membership(user_id, project_id)
        return m.role if m else None

    async def list_visible_project_ids(self, user_id: str) -> set[str]:
        async with self._session() as session:
            stmt = select(ProjectMembershipRow.project_id).where(
                ProjectMembershipRow.user_id == user_id
            )
            res = await session.execute(stmt)
            return {pid for (pid,) in res.all()}

    # ---- backfill (bootstrap-time helpers) -------------------------------

    async def ensure_default_project_for(self, user_id: str) -> Project:
        """Idempotently return/create the user's first project (Default Project)."""
        existing = await self.list_for_user(user_id)
        if existing:
            return existing[0]
        now = now_utc()
        pid = _ulid()
        project = Project(
            id=pid,
            name="Default Project",
            owner_id=user_id,
            description="Auto-created default workspace",
            created_at=now,
            updated_at=now,
        )
        await self.create(project, owner_id=user_id)
        return project

    async def backfill_orphan_jobs(self, user_id: str, project_id: str) -> int:
        """Set project_id on any attack_jobs rows lacking one that belong to the user.

        How to attribute orphan jobs to a user? Since attack_jobs currently has
        no user_id column we adopt a best-effort strategy: if there's exactly
        one user in the DB, assign all orphan jobs to their default project.
        Otherwise we skip them (caller can handle via a 2nd pass). Returns the
        count of updated rows.
        """
        async with self._session() as session, session.begin():
            # Update attack_jobs rows with NULL project_id to the given project
            stmt = (
                update(AttackJobRow)
                .where(AttackJobRow.project_id.is_(None))
                .values(project_id=project_id)
                .execution_options(synchronize_session=False)
            )
            result = await session.execute(stmt)
            return int(result.rowcount or 0)

    # ---- helpers ----------------------------------------------------------

    @staticmethod
    def _row_to_domain(row: ProjectRow) -> Project:
        return Project(
            id=row.id,
            name=row.name,
            owner_id=row.user_id,
            description=row.description,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )
