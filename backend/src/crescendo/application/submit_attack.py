import uuid

from crescendo.application.ports.inbound import SubmitAttackCommand, SubmitAttackPort
from crescendo.application.ports.outbound import JobRepositoryPort, TaskQueuePort
from crescendo.domain.models import AttackJob


class InvalidModelsError(ValueError):
    """当请求包含后端无法运行的模型时抛出。"""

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
    ) -> None:
        # 依赖通过端口传入，因此测试可以传入假对象。
        self._repo = repo
        self._queue = queue
        self._available = available_models

    async def execute(self, command: SubmitAttackCommand) -> AttackJob:
        # 应用层验证：拒绝此处无法执行的模型。
        invalid = [
            model for model in command.models
            if model not in self._available
        ]
        if invalid:
            raise InvalidModelsError(invalid, self._available)

        # 领域创建保留在领域模型工厂内。
        job = AttackJob.create(
            job_id=str(uuid.uuid4()),
            objective=command.objective,
            models=command.models,
            strategy_kind=command.strategy,
            max_turns=command.max_turns,
            temperature=command.temperature,
            seed=command.seed,
        )

        # 用例协调持久化和队列移交。
        await self._repo.save(job)
        await self._queue.enqueue(job.id)
        return job