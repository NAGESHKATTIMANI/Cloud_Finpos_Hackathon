"""FastAPI application factory — entry point for the backend."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config.settings import settings
from app.database.init_db import initialize_database
from app.middleware.middleware import RequestIdMiddleware
from app.routes.api import api_router
from app.schemas.base import error_response


logging.basicConfig(
    level=settings.LOG_LEVEL,
    format="%(asctime)s | %(name)-25s | %(levelname)-7s | %(message)s",
)
logger = logging.getLogger("finops")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: initialize schema only. Shutdown: cleanup."""
    logger.info("🚀 Starting %s v%s", settings.APP_NAME, settings.APP_VERSION)
    logger.info("📦 Database: %s", settings.DATABASE_URL)

    initialize_database()

    yield

    logger.info("👋 Shutting down %s", settings.APP_NAME)


def create_app() -> FastAPI:
    """Factory function for the FastAPI application."""
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        debug=settings.DEBUG,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS middleware — allow frontend dev server
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Request ID + timing middleware
    app.add_middleware(RequestIdMiddleware)

    # Mount all API routes under /api/v1
    app.include_router(api_router, prefix=settings.API_PREFIX)

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        code = "NOT_FOUND" if exc.status_code == 404 else "HTTP_ERROR"
        return JSONResponse(
            status_code=exc.status_code,
            content=error_response(request, code, str(exc.detail)),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=422,
            content=error_response(request, "VALIDATION_ERROR", "Invalid request parameters", exc.errors()),
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled API error")
        return JSONResponse(
            status_code=500,
            content=error_response(request, "INTERNAL_ERROR", "Unexpected server error"),
        )

    @app.get("/health")
    def health():
        return {"status": "healthy", "version": settings.APP_VERSION}

    return app


app = create_app()
