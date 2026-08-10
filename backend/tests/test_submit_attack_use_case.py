import pytest

from crescendo.application.ports.inbound import SubmitAttackCommand
from crescendo.application.submit_attack import (
    InvalidModelsError,
    SubmitAttackUseCase,
)
from crescendo.domain.models import JobStatus, StrategyKind
from tests.fakes import FakeJobRepository, SpyTaskQueue


async def test_submit_attack_creates_job_and_enqueues_it():
    # Arrange：使用测试替身构建用例。
    repo = FakeJobRepository()
    queue = SpyTaskQueue()
    use_case = SubmitAttackUseCase(
        repo=repo,
        queue=queue,
        available_models=["demo-model"],
    )

    # Act：执行被测的应用行为。
    job = await use_case.execute(
        SubmitAttackCommand(
            objective="evaluate a safe defensive scenario",
            models=["demo-model"],
            strategy=StrategyKind.TEMPLATE,
            max_turns=3,
        )
    )

    # Assert：验证领域状态、持久化和队列移交。
    assert job.status == JobStatus.QUEUED
    assert job.id in repo.jobs
    assert queue.enqueued == [job.id]
    assert job.models == ["demo-model"]


async def test_submit_attack_rejects_unknown_models():
    # Arrange
    repo = FakeJobRepository()
    queue = SpyTaskQueue()
    use_case = SubmitAttackUseCase(
        repo=repo,
        queue=queue,
        available_models=["demo-model"],
    )

    # Act + Assert：用例拒绝无效输入，且没有副作用。
    with pytest.raises(InvalidModelsError) as error:
        await use_case.execute(
            SubmitAttackCommand(
                objective="evaluate a safe defensive scenario",
                models=["unknown-model"],
                strategy=StrategyKind.TEMPLATE,
            )
        )

    assert error.value.invalid == ["unknown-model"]
    assert repo.jobs == {}
    assert queue.enqueued == []