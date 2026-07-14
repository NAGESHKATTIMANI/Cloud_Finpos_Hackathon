"""ETL-backed application and resource list endpoints."""

from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.repositories.explorer_repository import ExplorerRepository
from app.schemas.base import BaseResponse, success_response
from app.schemas.filters import GlobalFilters
from app.services.explorer_service import ExplorerService

router = APIRouter(tags=["explorers"])


def _service(db: Session = Depends(get_db)) -> ExplorerService:
    return ExplorerService(ExplorerRepository(db))


def _filters(date_from: Optional[date], date_to: Optional[date]) -> GlobalFilters:
    return GlobalFilters(date_from=date_from, date_to=date_to)


@router.get("/applications", response_model=BaseResponse[list[dict]])
def list_applications(request: Request, date_from: Optional[date] = Query(None), date_to: Optional[date] = Query(None), service: ExplorerService = Depends(_service)):
    return success_response(service.list_applications(_filters(date_from, date_to)), request)


@router.get("/resources", response_model=BaseResponse[list[dict]])
def list_resources(request: Request, date_from: Optional[date] = Query(None), date_to: Optional[date] = Query(None), service: ExplorerService = Depends(_service)):
    return success_response(service.list_resources(_filters(date_from, date_to)), request)
