"""AI Recommendation endpoints (Phase 7)."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.repositories.anomaly_repository import RecommendationRepository
from app.schemas.anomaly import RecommendationSummary
from app.schemas.base import BaseResponse, success_response
from app.services.recommendation_service import RecommendationService

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


def _get_service(db: Session = Depends(get_db)) -> RecommendationService:
    return RecommendationService(RecommendationRepository(db))


@router.get("", response_model=BaseResponse[RecommendationSummary])
def get_recommendations(request: Request, service: RecommendationService = Depends(_get_service)):
    """Return AI-generated cost optimization recommendations."""
    data = service.get_recommendations()
    return success_response(data, request)
