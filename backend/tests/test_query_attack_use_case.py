import pytest

from crescendo.application.query_attack import JobNotFoundError, QueryAttackUseCase
from crescendo.domain.models import AttackJob, StrategyKind
from tests.fakes import FakeJobRepository


async def test_query_attack_returns_existing_job():
    # Arrange：准备一个已包含一个作业的仓储。
    repo = FakeJobRepository()
    job = AttackJob.create(
        job_id="job-1",
        objective="evaluate a safe defensive scenario",
        models=["demo-model"],
        strategy_kind=StrategyKind.TEMPLATE,
        max_turns=3,
    )
    await repo.save(job)

    use_case = QueryAttackUseCase(repo=repo)

    # Act
    found = await use_case.get("job-1")

    # Assert：用例返回仓储中的确切领域对象。
    assert found is job


async def test_query_attack_raises_when_job_is_missing():
    # Arrange
    repo = FakeJobRepository()
    use_case = QueryAttackUseCase(repo=repo)

    # Act + Assert
    with pytest.raises(JobNotFoundError) as error:
        await use_case.get("missing-job")

    assert error.value.job_id == "missing-job"