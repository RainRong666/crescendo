from dataclasses import dataclass

from crescendo.adapters.outbound.memory.job_repository import InMemoryJobRepository
from crescendo.adapters.outbound.memory.task_queue import InMemoryTaskQueue
from crescendo.application.ports.inbound import QueryAttackPort, SubmitAttackPort
from crescendo.application.ports.outbound import JobRepositoryPort, TaskQueuePort
from crescendo.application.query_attack import QueryAttackUseCase
from crescendo.application.submit_attack import SubmitAttackUseCase


@dataclass
class Container:
    repo: JobRepositoryPort
    queue: TaskQueuePort
    submit_attack: SubmitAttackPort
    query_attack: QueryAttackPort


def build_container() -> Container:
    # 在应用边缘选择具体适配器。
    repo = InMemoryJobRepository()
    queue = InMemoryTaskQueue()

    # 将用例与端口连接。用例不知道这些是内存适配器。
    return Container(
        repo=repo,
        queue=queue,
        submit_attack=SubmitAttackUseCase(
            repo=repo,
            queue=queue,
            available_models=["demo-model"],
        ),
        query_attack=QueryAttackUseCase(repo=repo),
    )