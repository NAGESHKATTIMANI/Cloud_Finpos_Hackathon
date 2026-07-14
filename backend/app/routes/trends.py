from datetime import date
from typing import Optional

from fastapi import APIRouter, Query

from app.database.connection import SessionLocal
from app.repositories.cost_repository import CostRepository
from app.schemas.filters import GlobalFilters

router = APIRouter()


@router.get("/trends")
def get_cost_trends(
    date_from: Optional[date] = Query(None),
    date_to: Optional[date] = Query(None),
    days: int = Query(30, ge=1, le=365),
):
    filters = GlobalFilters(date_from=date_from, date_to=date_to)
    db = SessionLocal()
    try:
        repo = CostRepository(db)
        return repo.get_trend_response(filters, days=days)
    finally:
        db.close()