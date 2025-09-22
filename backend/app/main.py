from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .logging import configure_logging, logger
from .middleware import CorrelationIdMiddleware
from .errors import http_exception_handler, validation_exception_handler, unhandled_exception_handler, UpstreamTimeout, upstream_timeout_handler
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
    app.add_exception_handler(UpstreamTimeout, upstream_timeout_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    # FastAPI-native
    from fastapi.exceptions import RequestValidationError
    from fastapi import HTTPException as FastAPIHTTPException
    app.add_exception_handler(FastAPIHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)

    app.include_router(api_router)
    logger.info("app_started", level=settings.log_level)
    return app

app = create_app()
