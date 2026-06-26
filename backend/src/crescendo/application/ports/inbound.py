"""Inbound (driving) ports — implemented by application use cases."""
from __future__ import annotations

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
    """Accept a new attack job: validate, persist, enqueue."""

    async def execute(self, cmd: SubmitAttackCommand) -> AttackJob: ...


class QueryAttackPort(Protocol):
    """Read job status and results for polling."""

    async def get(self, job_id: str) -> AttackJob: ...


class RunJobPort(Protocol):
    """Execute a queued attack job (worker entry)."""

    async def execute(self, job_id: str) -> None: ...
