"""Project routes - thin: validate via DTO, call a use case, map to DTO."""
from __future__ import annotations

from fastapi import APIRouter, Request

from crescendo.adapters.inbound.http.dto import (
    CreateProjectRequest,
    ProjectDTO,
    ProjectListResponse,
    UpdateProjectRequest,
    project_to_dto,
)
from crescendo.application.ports.inbound import CreateProjectCommand, UpdateProjectCommand

router = APIRouter()


@router.post("", response_model=ProjectDTO, status_code=201)
async def create_project(payload: CreateProjectRequest, request: Request):
    container = request.app.state.container
    user_id = request.state.user_id
    project = await container.manage_projects.create_project(
        CreateProjectCommand(name=payload.name, description=payload.description),
        actor_user_id=user_id,
    )
    role = await container.project_store.get_user_role(user_id, project.id)
    return project_to_dto(project, role.value if role else "viewer")


@router.get("", response_model=ProjectListResponse)
async def list_projects(request: Request):
    container = request.app.state.container
    user_id = request.state.user_id
    projects = await container.manage_projects.list_projects(actor_user_id=user_id)
    dtos = []
    for p in projects:
        role = await container.project_store.get_user_role(user_id, p.id)
        dtos.append(project_to_dto(p, role.value if role else "viewer"))
    return ProjectListResponse(projects=dtos)


@router.get("/{project_id}", response_model=ProjectDTO)
async def get_project(project_id: str, request: Request):
    container = request.app.state.container
    user_id = request.state.user_id
    project = await container.manage_projects.get_project(project_id, actor_user_id=user_id)
    role = await container.project_store.get_user_role(user_id, project_id)
    return project_to_dto(project, role.value if role else "viewer")


@router.patch("/{project_id}", response_model=ProjectDTO)
async def update_project(project_id: str, payload: UpdateProjectRequest, request: Request):
    container = request.app.state.container
    user_id = request.state.user_id
    project = await container.manage_projects.update_project(
        UpdateProjectCommand(project_id=project_id, name=payload.name, description=payload.description),
        actor_user_id=user_id,
    )
    role = await container.project_store.get_user_role(user_id, project.id)
    return project_to_dto(project, role.value if role else "viewer")


@router.delete("/{project_id}", status_code=204)
async def delete_project(project_id: str, request: Request):
    container = request.app.state.container
    user_id = request.state.user_id
    await container.manage_projects.delete_project(project_id, actor_user_id=user_id)
    return None
