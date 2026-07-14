"""Base response envelope and metadata schemas."""

from datetime import datetime
from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, Field
from starlette.requests import Request

T = TypeVar("T")


class ResponseMeta(BaseModel):
    """Metadata included in every API response."""
    request_id: str = Field(default="", description="Correlation ID for tracing")
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    data_freshness: Optional[str] = None


class PaginationMeta(BaseModel):
    """Pagination metadata for list endpoints."""
    total_count: int = 0
    page: int = 1
    page_size: int = 20
    total_pages: int = 1


class BaseResponse(BaseModel, Generic[T]):
    """Standard API response envelope."""
    data: T
    meta: ResponseMeta = Field(default_factory=ResponseMeta)
    pagination: Optional[PaginationMeta] = None


class ErrorDetail(BaseModel):
    """Structured error detail."""
    code: str
    message: str
    details: Optional[Any] = None
    request_id: str = ""


class ErrorResponse(BaseModel):
    """Standard error envelope."""
    error: ErrorDetail


def success_response(data: T, request: Request, *, pagination: PaginationMeta | None = None) -> BaseResponse[T]:
    """Create the one response envelope used by every API route."""
    request_id = getattr(request.state, "request_id", "")
    return BaseResponse(data=data, meta=ResponseMeta(request_id=request_id), pagination=pagination)


def error_response(request: Request, code: str, message: str, details: Any = None) -> dict[str, Any]:
    """Create the one error envelope used by FastAPI exception handlers."""
    request_id = getattr(request.state, "request_id", "")
    return ErrorResponse(error=ErrorDetail(code=code, message=message, details=details, request_id=request_id)).model_dump()
