"""
Attack routes - thin: validate via DTO, call a use case, map to DTO.
No business logic, no try/except (global handlers cover errors).
"""
from __future__ import annotations

from fastapi import APIRouter, Query, Request

from crescendo.adapters.inbound.http.dto import (
    AttackJobDTO,
    AttackJobListResponse,
    SubmitAttackRequest,
    SubmitAttackResponse,
    job_to_dto,
)
from crescendo.application.ports.inbound import SubmitAttackCommand

router = APIRouter()


@router.post("", response_model=SubmitAttackResponse, status_code=202)
async def submit_attack(payload: SubmitAttackRequest, request: Request):
    container = request.app.state.container
    user_id = request.state.user_id
    job = await container.submit_attack.execute(
        SubmitAttackCommand(
            project_id=payload.project_id,
            objective=payload.objective,
            models=payload.models,
            strategy=payload.strategy,
            temperature=payload.temperature,
            max_turns=payload.max_turns,
            seed=payload.seed,
        ),
        actor_user_id=user_id,
    )
    return SubmitAttackResponse(
        job_id=job.id,
        project_id=job.project_id,
        status=job.status.value,
        objective=job.objective,
        strategy=job.strategy_kind.value,
        models=job.models,
        max_turns=job.max_turns,
    )


@router.get("", response_model=AttackJobListResponse)
async def list_attacks(
    project_id: str = Query(..., description="所属项目ID"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    request: Request = None,
):
    container = request.app.state.container
    user_id = request.state.user_id
    jobs = await container.query_attack.list_for_project(
        project_id,
        actor_user_id=user_id,
        limit=limit,
        offset=offset,
    )
    return AttackJobListResponse(jobs=[job_to_dto(j) for j in jobs], total=None)


@router.get("/{job_id}", response_model=AttackJobDTO)
async def get_attack(job_id: str, request: Request):
    container = request.app.state.container
    user_id = request.state.user_id
    job = await container.query_attack.get(job_id, actor_user_id=user_id)
    return job_to_dto(job)


@router.get("/{job_id}/trace", response_model=AttackJobDTO)
async def get_attack_trace(job_id: str, request: Request):
    """Durable trace straight from Postgres (audit/export)."""
    container = request.app.state.container
    user_id = request.state.user_id
    job = await container.query_attack.get(job_id, actor_user_id=user_id)
    return job_to_dto(job)
