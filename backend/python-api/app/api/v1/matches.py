from doxa_engine.analysis import analyze
from fastapi import APIRouter

from app.schemas.match import MatchRequest, MatchResponse

router = APIRouter()


@router.post("/matches", response_model=MatchResponse)
def create_match(payload: MatchRequest) -> dict:
    """Compare requirements locally. No account, storage or external model."""
    return analyze(**payload.model_dump())
