from crescendo.application.ports.outbound import JobRepositoryPort
from crescendo.domain.models import AttackJob


class InMemoryJobRepository(JobRepositoryPort):
    def __init__(self) -> None:
        self._jobs: dict[str, AttackJob] = {}

    async def save(self, job: AttackJob) -> None:
        self._jobs[job.id] = job

    async def get(self, job_id: str) -> AttackJob | None:
        return self._jobs.get(job_id)