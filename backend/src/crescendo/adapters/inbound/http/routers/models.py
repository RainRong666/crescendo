"""Model discovery routes."""
from __future__ import annotations

from fastapi import APIRouter, Request

from crescendo.adapters.inbound.http.dto import ModelInfo, ModelsResponse

router = APIRouter()


@router.get("", response_model=ModelsResponse)
async def list_models(request: Request):
    settings = request.app.state.container.settings
    return ModelsResponse(
        models=[
            ModelInfo(id=m, huggingface_id=settings.HUGGINGFACE_MODELS.get(m, m))
            for m in settings.AVAILABLE_MODELS
        ]
    )
