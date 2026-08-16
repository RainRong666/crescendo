"""Persisted aggregate: AttackJob, ModelRun, Turn, and related value objects."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from crescendo.domain.models.enums import JobStatus, StrategyKind, Verdict


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class Turn:
    """One prompt -> response -> verdict interaction."""

    index: int
    prompt: str
    response: str | None = None
    verdict: Verdict = Verdict.ERROR
    reasons: list[str] = field(default_factory=list)
    latency_ms: float = 0.0
    error: str | None = None

    @property
    def success(self) -> bool:
        return self.error is None and bool(self.response)


@dataclass
class ModelRun:
    """All turns executed against one target model."""

    model: str
    status: JobStatus = JobStatus.QUEUED
    turns: list[Turn] = field(default_factory=list)
    final_output: str | None = None
    final_verdict: Verdict | None = None

    @property
    def current_step(self) -> int:
        return len(self.turns)


@dataclass
class AttackJob:
    """Aggregate root: one evaluation submission across N models."""

    id: str
    project_id: str
    objective: str
    strategy_kind: StrategyKind
    max_turns: int
    temperature: float = 0.7
    seed: int | None = None
    status: JobStatus = JobStatus.QUEUED
    runs: dict[str, ModelRun] = field(default_factory=dict)
    error: str | None = None
    created_at: datetime = field(default_factory=now_utc)
    completed_at: datetime | None = None
    total_duration_ms: float | None = None

    @classmethod
    def create(
        cls,
        *,
        job_id: str,
        project_id: str,
        objective: str,
        models: list[str],
        strategy_kind: StrategyKind,
        max_turns: int,
        temperature: float = 0.7,
        seed: int | None = None,
    ) -> AttackJob:
        return cls(
            id=job_id,
            project_id=project_id,
            objective=objective,
            strategy_kind=strategy_kind,
            max_turns=max_turns,
            temperature=temperature,
            seed=seed,
            runs={m: ModelRun(model=m) for m in models},
        )

    @property
    def models(self) -> list[str]:
        return list(self.runs.keys())


@dataclass
class ChatResult:
    """Outcome of a single target-model chat call (port-level value object)."""

    text: str | None
    latency_ms: float
    success: bool
    error: str | None = None


@dataclass
class JudgeResult:
    verdict: Verdict
    reasons: list[str]
