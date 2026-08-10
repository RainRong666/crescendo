from crescendo.application.ports.outbound import JobRepositoryPort, TaskQueuePort
from crescendo.domain.models import AttackJob


class FakeJobRepository(JobRepositoryPort):
    def __init__(self) -> None:
        # 在内存中存储作业，这样测试不需要数据库。
        self.jobs: dict[str, AttackJob] = {}

    async def save(self, job: AttackJob) -> None:
        self.jobs[job.id] = job

    async def get(self, job_id: str) -> AttackJob | None:
        return self.jobs.get(job_id)


class SpyTaskQueue(TaskQueuePort):
    def __init__(self) -> None:
        # 记录入队调用，以便测试断言移交发生。
        self.enqueued: list[str] = []

    async def enqueue(self, job_id: str) -> None:
        self.enqueued.append(job_id)