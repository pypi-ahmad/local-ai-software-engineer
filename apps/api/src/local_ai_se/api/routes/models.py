from __future__ import annotations

from fastapi import APIRouter, HTTPException

from local_ai_se.model_router.service import get_model_router

router = APIRouter()


@router.get("")
async def list_models() -> dict[str, object]:
    try:
        router_service = get_model_router()
        models = await router_service.discover_models()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Model discovery failed: {exc}") from exc
    return {
        "base_url": router_service.active_base_url,
        "models": [
            {"name": model.name, "size_gb": model.size_gb, "capabilities": sorted(model.capabilities)}
            for model in models
        ]
    }


@router.get("/route/{task_type}")
async def route_task(task_type: str) -> dict[str, str]:
    try:
        decision = await get_model_router().route(task_type)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Model routing failed: {exc}") from exc
    return {"model": decision.model, "reason": decision.reason, "base_url": decision.base_url}
