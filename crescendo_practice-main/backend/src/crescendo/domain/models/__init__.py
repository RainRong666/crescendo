"""
Domain models — pure Python, zero framework dependencies.

Package layout:
  enums.py         — JobStatus, Verdict, StrategyKind, ProjectRole
  attack_job.py    — persisted aggregate (AttackJob, ModelRun, Turn, …)
  attack_context.py — ephemeral per-model execution state
  project.py       — Project and ProjectMembership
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
from crescendo.domain.models.enums import JobStatus, ProjectRole, StrategyKind, Verdict
from crescendo.domain.models.project import Project, ProjectMembership
from crescendo.domain.models.user import User

__all__ = [
    "AttackContext",
    "AttackJob",
    "ChatResult",
    "JobStatus",
    "JudgeResult",
    "ModelRun",
    "Project",
    "ProjectMembership",
    "ProjectRole",
    "StrategyKind",
    "Turn",
    "User",
    "Verdict",
    "now_utc",
]
