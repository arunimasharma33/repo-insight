from fastapi import APIRouter, Depends

from app.agents.orchestrator import compare_repos
from app.models.db_models import User
from app.models.schemas import CompareRequest, CompareResponse
from app.services.auth_service import get_optional_user

router = APIRouter(prefix="/api", tags=["compare"])


@router.post("/compare", response_model=CompareResponse)
async def compare(request: CompareRequest, user: User | None = Depends(get_optional_user)) -> CompareResponse:
    """Clones and analyzes two repositories, then produces a side-by-side comparison."""
    return await compare_repos(
        request.repo_url_a, request.repo_url_b, request.audience, user_id=user.id if user else None
    )
