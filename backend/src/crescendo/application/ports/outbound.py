"""Outbound (driven) ports — implemented by adapters and strategies."""
from __future__ import annotations

from typing import Protocol, runtime_checkable

from crescendo.domain.models import (
    AttackContext,
    AttackJob,
    ChatResult,
    JobStatus,
    Project,
    ProjectMembership,
    ProjectRole,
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
    """Durable + cached persistence of attack jobs. Single write surface.

    All reads accept `visible_project_ids` — the set of project IDs the caller
    may access. Any job whose project_id is not in this set is treated as
    "not found" (returns None / empty list) — never raises PermissionDenied.
    """

    async def save(self, job: AttackJob) -> None: ...

    async def get(
        self, job_id: str, *, visible_project_ids: set[str] | None = None
    ) -> AttackJob | None: ...

    async def list_for_project(
        self,
        project_id: str,
        *,
        limit: int = 50,
        offset: int = 0,
        visible_project_ids: set[str] | None = None,
    ) -> list[AttackJob]: ...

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


class ProjectStorePort(Protocol):
    """Persistence for projects and memberships — enforces isolation at the data-access layer."""

    async def create(self, project: Project, owner_id: str) -> None:
        """Persist a project + insert an OWNER membership row."""
        ...

    async def update(self, project: Project) -> None: ...

    async def delete(self, project_id: str) -> None: ...

    async def get(self, project_id: str) -> Project | None: ...

    async def list_for_user(self, user_id: str) -> list[Project]:
        """Return all projects visible to user_id (via membership table)."""
        ...

    async def get_membership(
        self, user_id: str, project_id: str
    ) -> ProjectMembership | None:
        """Return the membership row if the user has access, else None."""
        ...

    async def get_user_role(
        self, user_id: str, project_id: str
    ) -> ProjectRole | None:
        """Return the user's role on a project, or None if no access."""
        ...

    async def list_visible_project_ids(self, user_id: str) -> set[str]:
        """All project IDs this user can see — used for cross-checks."""
        ...

    async def ensure_default_project_for(self, user_id: str) -> Project:
        """Create a 'Default Project' for a user if they have none. Used to backfill orphan attack_jobs."""
        ...

    async def backfill_orphan_jobs(self, user_id: str, project_id: str) -> int:
        """Set project_id on attack_jobs rows whose user has no project yet. Returns count updated."""
        ...
