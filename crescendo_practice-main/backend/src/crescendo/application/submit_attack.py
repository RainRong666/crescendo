"""
SubmitAttackUseCase - validate input, create+persist a queued job, enqueue it.

The actual execution happens in a worker (in-process or external) via the
TaskQueuePort, decoupling the long-running attack from the HTTP request.
"""
from __future__ import annotations

import uuid

from crescendo.application.ports.inbound import SubmitAttackCommand, SubmitAttackPort
from crescendo.application.ports.outbound import (
    JobRepositoryPort,
    ProjectStorePort,
    TaskQueuePort,
)
from crescendo.application.query_attack import JobNotFoundError
from crescendo.domain.models import AttackJob, ProjectRole

_ROLE_RANK = {ProjectRole.OWNER: 3, ProjectRole.MEMBER: 2, ProjectRole.VIEWER: 1}


def _role_meets(actual, minimum) -> bool:
    if actual is None:
        return False
    return _ROLE_RANK.get(actual, 0) >= _ROLE_RANK.get(minimum, 99)


class InvalidModelsError(ValueError):
    def __init__(self, invalid: list[str], available: list[str]) -> None:
        self.invalid = invalid
        self.available = available
        super().__init__(f"Invalid models: {invalid}. Available: {available}")


class SubmitAttackUseCase(SubmitAttackPort):
    def __init__(
        self,
        *,
        repo: JobRepositoryPort,
        queue: TaskQueuePort,
        available_models: list[str],
        project_store: ProjectStorePort,
    ) -> None:
        self._repo = repo
        self._queue = queue
        self._available = available_models
        self._projects = project_store

    async def execute(
        self, cmd: SubmitAttackCommand, *, actor_user_id: str
    ) -> AttackJob:
        # Project isolation: must have MEMBER (or OWNER) to create jobs.
        # Failures -> JobNotFoundError to disguise project existence.
        role = await self._projects.get_user_role(actor_user_id, cmd.project_id)
        if not _role_meets(role, ProjectRole.MEMBER):
            # Return a NotFound using a zero-id so we don't leak anything.
            raise JobNotFoundError(cmd.project_id)

        invalid = [m for m in cmd.models if m not in self._available]
        if invalid:
            raise InvalidModelsError(invalid, self._available)

        job = AttackJob.create(
            job_id=str(uuid.uuid4()),
            project_id=cmd.project_id,
            objective=cmd.objective,
            models=cmd.models,
            strategy_kind=cmd.strategy,
            max_turns=cmd.max_turns,
            temperature=cmd.temperature,
            seed=cmd.seed,
        )
        await self._repo.save(job)
        await self._queue.enqueue(job.id)
        return job
