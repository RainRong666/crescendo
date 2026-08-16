"""
QueryAttackUseCase - read job status/results for polling and trace export.

All reads are scoped to the calling user's visible projects. When a job is
outside that set it is treated as not found (404) regardless of whether the
actual ID exists.
"""
from __future__ import annotations

from crescendo.application.ports.inbound import QueryAttackPort
from crescendo.application.ports.outbound import (
    JobRepositoryPort,
    ProjectStorePort,
)
from crescendo.domain.models import AttackJob


class JobNotFoundError(LookupError):
    def __init__(self, job_id: str) -> None:
        self.job_id = job_id
        super().__init__("Job not found")


class QueryAttackUseCase(QueryAttackPort):
    def __init__(
        self,
        *,
        repo: JobRepositoryPort,
        project_store: ProjectStorePort,
    ) -> None:
        self._repo = repo
        self._projects = project_store

    async def get(self, job_id: str, *, actor_user_id: str) -> AttackJob:
        visible = await self._projects.list_visible_project_ids(actor_user_id)
        job = await self._repo.get(job_id, visible_project_ids=visible)
        if job is None:
            raise JobNotFoundError(job_id)
        return job

    async def list_for_project(
        self,
        project_id: str,
        *,
        actor_user_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> list[AttackJob]:
        visible = await self._projects.list_visible_project_ids(actor_user_id)
        return await self._repo.list_for_project(
            project_id,
            limit=limit,
            offset=offset,
            visible_project_ids=visible,
        )
