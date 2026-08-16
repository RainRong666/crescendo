"""
Project management use cases — create / list / get / update / delete.

All failures due to "no access" are surfaced as `ProjectNotFoundError` so the
HTTP layer can return 404 (same as truly missing) rather than 403.
"""
from __future__ import annotations

import uuid
from datetime import timezone

from crescendo.application.ports.inbound import (
    CreateProjectCommand,
    ProjectManagementPort,
    UpdateProjectCommand,
)
from crescendo.application.ports.outbound import ProjectStorePort
from crescendo.domain.models import Project, ProjectRole, now_utc

# Role hierarchy for permission checks
_ROLE_RANK = {
    ProjectRole.OWNER: 3,
    ProjectRole.MEMBER: 2,
    ProjectRole.VIEWER: 1,
}


class ProjectNotFoundError(LookupError):
    """Raised when a project doesn't exist OR the caller can't see it."""

    def __init__(self, project_id: str) -> None:
        self.project_id = project_id
        super().__init__("Project not found")


def _role_meets(actual: ProjectRole | None, minimum: ProjectRole) -> bool:
    if actual is None:
        return False
    return _ROLE_RANK.get(actual, 0) >= _ROLE_RANK.get(minimum, 99)


class ProjectManagementUseCase(ProjectManagementPort):
    def __init__(self, *, project_store: ProjectStorePort) -> None:
        self._store = project_store

    # --- helpers --------------------------------------------------------

    async def _project_or_404(
        self, project_id: str, *, actor_user_id: str, min_role: ProjectRole
    ) -> Project:
        """Return the project if it exists AND user meets the role, else 404."""
        role = await self._store.get_user_role(actor_user_id, project_id)
        if not _role_meets(role, min_role):
            raise ProjectNotFoundError(project_id)
        project = await self._store.get(project_id)
        # Double check existence (membership table and projects table in sync)
        if project is None:
            raise ProjectNotFoundError(project_id)
        return project

    # --- public API -----------------------------------------------------

    async def create_project(
        self, cmd: CreateProjectCommand, *, actor_user_id: str
    ) -> Project:
        name = cmd.name.strip()
        if not name:
            raise ValueError("Project name must not be empty")
        if len(name) > 128:
            raise ValueError("Project name too long (max 128 chars)")
        desc = cmd.description.strip() if cmd.description else None
        if desc and len(desc) > 512:
            raise ValueError("Project description too long (max 512 chars)")
        now = now_utc()
        project = Project(
            id=uuid.uuid4().hex,
            name=name,
            owner_id=actor_user_id,
            description=desc,
            created_at=now,
            updated_at=now,
        )
        await self._store.create(project, owner_id=actor_user_id)
        return project

    async def list_projects(self, *, actor_user_id: str) -> list[Project]:
        return await self._store.list_for_user(actor_user_id)

    async def get_project(
        self, project_id: str, *, actor_user_id: str
    ) -> Project:
        # VIEWER is enough to "see" metadata
        return await self._project_or_404(
            project_id, actor_user_id=actor_user_id, min_role=ProjectRole.VIEWER
        )

    async def update_project(
        self, cmd: UpdateProjectCommand, *, actor_user_id: str
    ) -> Project:
        # Only OWNER can rename/edit metadata
        project = await self._project_or_404(
            cmd.project_id, actor_user_id=actor_user_id, min_role=ProjectRole.OWNER
        )
        changed = False
        if cmd.name is not None:
            name = cmd.name.strip()
            if not name:
                raise ValueError("Project name must not be empty")
            if len(name) > 128:
                raise ValueError("Project name too long")
            project.name = name
            changed = True
        if cmd.description is not None:
            desc = cmd.description.strip() or None
            if desc and len(desc) > 512:
                raise ValueError("Project description too long")
            project.description = desc
            changed = True
        if changed:
            project.updated_at = now_utc()
            await self._store.update(project)
        return project

    async def delete_project(
        self, project_id: str, *, actor_user_id: str
    ) -> None:
        # Only OWNER can delete. Check role first, then delete. If no access, 404.
        role = await self._store.get_user_role(actor_user_id, project_id)
        if not _role_meets(role, ProjectRole.OWNER):
            raise ProjectNotFoundError(project_id)
        await self._store.delete(project_id)
