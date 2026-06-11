"""
Domain models — pure Python, zero framework dependencies.

Package layout:
  enums.py         — JobStatus, Verdict, StrategyKind
  attack_job.py    — persisted aggregate (AttackJob, ModelRun, Turn, …)
  attack_context.py — ephemeral per-model execution state
"""
from crescendo.domain.models.attack_context import AttackContext
from crescendo.domain.models.attack_job import (
    AttackJob,
    ChatResult,
    JudgeResult,
    ModelRun,
    Turn,
    now_utc,
)
from crescendo.domain.models.enums import JobStatus, StrategyKind, Verdict

__all__ = [
    "AttackContext",
    "AttackJob",
    "ChatResult",
    "JobStatus",
    "JudgeResult",
    "ModelRun",
    "StrategyKind",
    "Turn",
    "Verdict",
    "now_utc",
]
