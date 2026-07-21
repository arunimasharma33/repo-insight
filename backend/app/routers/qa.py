from fastapi import APIRouter, HTTPException

from app.agents.orchestrator import answer_question
from app.models.schemas import QARequest, QAResponse

router = APIRouter(prefix="/api", tags=["qa"])


@router.post("/qa", response_model=QAResponse)
async def qa(request: QARequest) -> QAResponse:
    """Answers a natural-language question about a previously analyzed repo."""
    try:
        return await answer_question(request.session_id, request.question, request.audience)
    except KeyError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc) + " — analyze the repository again to start a new session.",
        ) from exc
