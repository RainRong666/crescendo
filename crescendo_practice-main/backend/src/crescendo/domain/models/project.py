"""Project domain model - pure dataclass, no framework deps."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from crescendo.domain.models.enums import ProjectRole


@dataclass
class Project:
    """A user-owned workspace for grouping attack jobs."""

    id: str
    name: str
    owner_id: str
    description: str | None
    created_at: datetime
    updated_at: datetime


@dataclass
class ProjectMembership:
    """Associates a user with a project under a specific role."""

    project_id: str
    user_id: str
    role: ProjectRole
    joined_at: datetime
