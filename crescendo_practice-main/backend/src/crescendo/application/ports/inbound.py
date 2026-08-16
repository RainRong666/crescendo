"""Inbound (driving) ports — implemented by application use cases."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from crescendo.domain.models import AttackJob, Project, StrategyKind


@dataclass
class SubmitAttackCommand:
    project_id: str
    objective: str
    models: list[str]
    strategy: StrategyKind
    temperature: float = 0.7
    max_turns: int = 10
    seed: int | None = None


class SubmitAttackPort(Protocol):
    """Accept a new attack job: validate, persist, enqueue."""

    async def execute(
        self, cmd: SubmitAttackCommand, *, actor_user_id: str
    ) -> AttackJob: ...


class QueryAttackPort(Protocol):
    """Read job status and results — scoped to user's visible projects."""

    async def get(self, job_id: str, *, actor_user_id: str) -> AttackJob: ...

    async def list_for_project(
        self,
        project_id: str,
        *,
        actor_user_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> list[AttackJob]: ...


class RunJobPort(Protocol):
    """Execute a queued attack job (worker entry)."""

    async def execute(self, job_id: str) -> None: ...


# --- Project management ----------------------------------------------------


@dataclass
class CreateProjectCommand:
    name: str
    description: str | None = None


@dataclass
class UpdateProjectCommand:
    project_id: str
    name: str | None = None
    description: str | None = None


class ProjectManagementPort(Protocol):
    """CRUD + access checks for projects."""

    async def create_project(
        self, cmd: CreateProjectCommand, *, actor_user_id: str
    ) -> Project: ...

    async def list_projects(self, *, actor_user_id: str) -> list[Project]: ...

    async def get_project(
        self, project_id: str, *, actor_user_id: str
    ) -> Project: ...

    async def update_project(
        self, cmd: UpdateProjectCommand, *, actor_user_id: str
    ) -> Project: ...

    async def delete_project(
        self, project_id: str, *, actor_user_id: str
    ) -> None: ...
