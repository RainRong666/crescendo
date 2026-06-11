"""Inbound (driving) ports — implemented by application use cases."""
from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from crescendo.domain.models import AttackJob

if TYPE_CHECKING:
    from crescendo.application.submit_attack import SubmitAttackCommand


class SubmitAttackPort(Protocol):
    """Accept a new attack job: validate, persist, enqueue."""

    async def execute(self, cmd: SubmitAttackCommand) -> AttackJob: ...


class QueryAttackPort(Protocol):
    """Read job status and results for polling."""

    async def get(self, job_id: str) -> AttackJob: ...


class RunJobPort(Protocol):
    """Execute a queued attack job (worker entry)."""

    async def execute(self, job_id: str) -> None: ...
