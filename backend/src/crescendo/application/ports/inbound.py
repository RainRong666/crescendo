from dataclasses import dataclass
from typing import Protocol

from crescendo.domain.models import AttackJob, StrategyKind


@dataclass
class SubmitAttackCommand:
    objective: str
    models: list[str]
    strategy: StrategyKind
    temperature: float = 0.7
    max_turns: int = 10
    seed: int | None = None


class SubmitAttackPort(Protocol):
    async def execute(self, command: SubmitAttackCommand) -> AttackJob: ...


class QueryAttackPort(Protocol):
    async def get(self, job_id: str) -> AttackJob: ...