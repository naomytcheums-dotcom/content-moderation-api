from fastapi import APIRouter, Depends, HTTPException

from app.auth import require_api_key
from app.schemas import ModerateRequest, ModerateResponse
from app.services.moderator import ModerationError, moderate_text

router = APIRouter(prefix="/api", tags=["moderation"])


@router.post("/moderate", response_model=ModerateResponse, dependencies=[Depends(require_api_key)])
async def moderate(payload: ModerateRequest) -> ModerateResponse:
    try:
        result = moderate_text(payload.text)
    except ModerationError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return ModerateResponse(**result)


@router.get("/health")
async def health() -> dict:
    return {"status": "ok"}
