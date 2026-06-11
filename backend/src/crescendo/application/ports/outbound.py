"""Outbound (driven) ports — implemented by adapters and strategies."""
from __future__ import annotations

from typing import Protocol, runtime_checkable

from crescendo.domain.models import (
    AttackContext,
    AttackJob,
    ChatResult,
    JobStatus,
    Turn,
    Verdict,
)


@runtime_checkable
class AttackStrategy(Protocol):
    """Produces the next prompt for the current context, or None to stop."""

    async def next_prompt(self, ctx: AttackContext) -> str | None: ...


class TargetModelPort(Protocol):
    """A target LLM under evaluation."""

    async def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
    ) -> ChatResult: ...


class AttackerLLMPort(Protocol):
    """
    The attacker LLM (e.g. Gemini) used by gemini/reactive strategies to
    author or adapt prompts. Thin text-in/text-out so strategies stay free of
    any specific SDK and remain unit-testable with a fake.
    """

    async def complete(self, messages: list[dict[str, str]], *, temperature: float) -> str: ...


class JudgePort(Protocol):
    """Classifies a single target response into a Verdict."""

    def judge(self, response: str | None, *, error: str | None = None) -> tuple[Verdict, list[str]]: ...


class JobRepositoryPort(Protocol):
    """Durable + cached persistence of attack jobs. Single write surface."""

    async def save(self, job: AttackJob) -> None: ...

    async def get(self, job_id: str) -> AttackJob | None: ...

    async def append_turn(self, job_id: str, model: str, turn: Turn) -> None: ...

    async def update_job_status(
        self,
        job_id: str,
        status: JobStatus,
        *,
        error: str | None = None,
        total_duration_ms: float | None = None,
    ) -> None: ...

    async def update_model_run(
        self,
        job_id: str,
        model: str,
        *,
        status: JobStatus,
        final_output: str | None = None,
        final_verdict: Verdict | None = None,
    ) -> None: ...


class TaskQueuePort(Protocol):
    """Hands a queued job off to a worker runtime (in-process or external)."""

    async def enqueue(self, job_id: str) -> None: ...
