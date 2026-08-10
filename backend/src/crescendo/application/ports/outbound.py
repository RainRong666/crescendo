from typing import Protocol

from crescendo.domain.models import AttackJob


class JobRepositoryPort(Protocol):
    async def save(self, job: AttackJob) -> None: ...

    async def get(self, job_id: str) -> AttackJob | None: ...


class TaskQueuePort(Protocol):
    async def enqueue(self, job_id: str) -> None: ...