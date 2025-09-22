from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from .logging import configure_logging, logger
from .middleware import CorrelationIdMiddleware
from .errors import (
    AppError,
    app_error_handler,
    http_exception_handler,
    validation_exception_handler,
    unhandled_exception_handler,
    UpstreamTimeout,
    upstream_timeout_handler,
)
from .db import Base, engine
from .api.router import api_router
from .settings import settings

def create_app() -> FastAPI:
    configure_logging(settings.log_level)
    app = FastAPI(
        title="Granola Lite Backend + RAG",
        version="1.0.0",
        description="FastAPI backend with RAG, Qdrant vector store, and OpenAI integration.",
        contact={"name": "Engineering", "email": "eng@example.com"},
        license_info={"name": "MIT"},
    )

    # DB init (for assessment). For prod: Alembic migrations.
    Base.metadata.create_all(bind=engine)

    app.add_middleware(CorrelationIdMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Error handlers
    app.add_exception_handler(AppError, app_error_handler)
    app.add_exception_handler(UpstreamTimeout, upstream_timeout_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(ValidationError, validation_exception_handler)
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    app.include_router(api_router)
    logger.info("app_started", level=settings.log_level)
    return app

app = create_app()
