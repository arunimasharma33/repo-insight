from fastapi import APIRouter, HTTPException

from app.agents.orchestrator import enhance_docs
from app.models.schemas import DocEnhanceRequest, DocEnhanceResponse

router = APIRouter(prefix="/api", tags=["docs"])


@router.post("/docs/enhance", response_model=DocEnhanceResponse)
async def enhance(request: DocEnhanceRequest) -> DocEnhanceResponse:
    """Generates an improved README for a previously analyzed repo."""
    try:
        return await enhance_docs(request.session_id)
    except KeyError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc) + " — analyze the repository again to start a new session.",
        ) from exc
