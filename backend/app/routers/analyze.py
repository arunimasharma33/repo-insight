from fastapi import APIRouter, Depends

from app.agents.orchestrator import run_full_analysis
from app.models.db_models import User
from app.models.schemas import AnalyzeRequest, AnalyzeResponse
from app.services.auth_service import get_optional_user

router = APIRouter(prefix="/api", tags=["analyze"])


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest, user: User | None = Depends(get_optional_user)) -> AnalyzeResponse:
    """
    Clones a public GitHub repository, indexes it, and runs the
    summary / runtime / architecture / walkthrough analysis in one shot.
    If the caller is signed in, the result is also saved to their history.
    """
    return await run_full_analysis(
        request.repo_url, request.branch, request.audience, user_id=user.id if user else None
    )
