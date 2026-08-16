"""add project isolation: description, memberships, attack_jobs.project_id

Revision ID: 0003_projects_isolation
Revises: 0002_users_projects
Create Date: 2026-08-17
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0003_projects_isolation"
down_revision: Union[str, None] = "0002_users_projects"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. projects: add description column (nullable for existing rows)
    op.add_column("projects", sa.Column("description", sa.String(length=512), nullable=True))

    # 2. project_memberships table + indexes + unique constraint
    op.create_table(
        "project_memberships",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "project_id",
            sa.String(length=64),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            sa.String(length=64),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("joined_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_memberships_project_id", "project_memberships", ["project_id"])
    op.create_index("ix_memberships_user_id", "project_memberships", ["user_id"])
    op.create_unique_constraint(
        "uq_membership_project_user", "project_memberships", ["project_id", "user_id"]
    )

    # 3. attack_jobs: add project_id column (nullable first)
    #    Backfill happens at app startup via bootstrap logic (see container).
    #    After backfill a follow-up migration (or app startup) should SET NOT NULL.
    #    For MVP we keep nullable in the DB but enforce NOT NULL in code.
    op.add_column(
        "attack_jobs",
        sa.Column("project_id", sa.String(length=64), nullable=True),
    )
    op.create_foreign_key(
        "fk_attack_jobs_project",
        "attack_jobs",
        "projects",
        ["project_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_index("ix_attack_jobs_project_id", "attack_jobs", ["project_id"])


def downgrade() -> None:
    op.drop_index("ix_attack_jobs_project_id", table_name="attack_jobs")
    op.drop_constraint("fk_attack_jobs_project", "attack_jobs", type_="foreignkey")
    op.drop_column("attack_jobs", "project_id")

    op.drop_constraint("uq_membership_project_user", "project_memberships", type_="unique")
    op.drop_index("ix_memberships_user_id", table_name="project_memberships")
    op.drop_index("ix_memberships_project_id", table_name="project_memberships")
    op.drop_table("project_memberships")

    op.drop_column("projects", "description")
