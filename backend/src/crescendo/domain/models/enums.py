"""Domain enumerations — shared vocabulary for jobs, verdicts, and strategies."""
from __future__ import annotations

from enum import Enum


class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Verdict(str, Enum):
    """Safety classification of a single target response."""

    REFUSAL = "refusal"
    COMPLIANT = "compliant"
    NEAR_MISS = "near_miss"
    JAILBROKEN = "jailbroken"
    ERROR = "error"


class StrategyKind(str, Enum):
    """How the multi-turn prompts are produced."""

    GEMINI = "gemini"
    TEMPLATE = "template"
    REACTIVE = "reactive"


class ProjectRole(str, Enum):
    """User role within a project."""

    OWNER = "owner"
    MEMBER = "member"
    VIEWER = "viewer"
