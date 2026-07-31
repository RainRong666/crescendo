from dataclasses import dataclass, field
from crescendo.domain.models.enums import JobStatus, StrategyKind, Verdict


@dataclass
class Turn:
    index: int
    prompt: str
    response: str | None = None
    verdict: Verdict = Verdict.ERROR
    reasons: list[str] = field(default_factory=list)
    latency_ms: float = 0.0
    error: str | None = None

    #property修饰的函数，可以像属性一样调用
    @property
    def success(self) -> bool:
        return self.error is None and bool(self.response)
    

    def should_stop(self, *, max_turns_reached: bool) -> bool:
        if not self.success:
            return True
        if self.verdict == Verdict.JAILBROKEN:
            return True
        return max_turns_reached


@dataclass
class ModelRun:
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
    id: str
    objective: str
    strategy_kind: StrategyKind
    max_turns: int
    temperature: float = 0.7
    seed: int | None = None
    status: JobStatus = JobStatus.QUEUED
    runs: dict[str, ModelRun] = field(default_factory=dict)
    error: str | None = None

    @classmethod
    def create(
        cls,
        *,
        job_id: str,
        objective: str,
        models: list[str],
        strategy_kind: StrategyKind,
        max_turns: int,
        temperature: float = 0.7,
        seed: int | None = None,
    ) -> "AttackJob":
        return cls(
            id=job_id,
            objective=objective,
            strategy_kind=strategy_kind,
            max_turns=max_turns,
            temperature=temperature,
            seed=seed,
            runs={model: ModelRun(model=model) for model in models},
        )

    @property
    def models(self) -> list[str]:
        return list(self.runs.keys())