from crescendo.application.ports.outbound import TaskQueuePort


class InMemoryTaskQueue(TaskQueuePort):
    def __init__(self) -> None:
        self.enqueued: list[str] = []

    async def enqueue(self, job_id: str) -> None:
        self.enqueued.append(job_id)