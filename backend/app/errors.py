# backend/app/errors.py
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from typing import Any, Dict
from .logging import logger

def error_payload(code: str, message: str, details: Dict[str, Any] | None = None):
    return {"error": {"code": code, "message": message, "details": details or {}}}

class AppError(Exception):
    def __init__(self, code: str, message: str, status_code: int, details: dict | None = None):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}

class BadRequestError(AppError):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__("bad_request", message, 400, details)

class TranscriptionError(AppError):
    def __init__(self, message: str = "Transcription failed.", details: dict | None = None):
        super().__init__("transcription_failed", message, 500, details)


async def app_error_handler(request: Request, exc: AppError):
    logger.warning("app_error", code=exc.code, message=exc.message)
    return JSONResponse(
        status_code=exc.status_code,
        content=error_payload(exc.code, exc.message, exc.details)
    )

async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning("http_error", status_code=exc.status_code, detail=str(exc.detail))
    return JSONResponse(status_code=exc.status_code, content=error_payload("http_error", str(exc.detail)))

async def validation_exception_handler(request: Request, exc: ValidationError):
    errors_list = exc.errors()
    for e in errors_list:
        ctx = e.get("ctx")
        if ctx and "error" in ctx:
            ctx["error"] = str(ctx["error"])
    logger.warning("validation_error", errors=errors_list)
    return JSONResponse(
        status_code=422,
        content=error_payload("validation_error", "Validation failed", {"errors": errors_list})
    )

async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("unhandled_exception")
    return JSONResponse(status_code=500, content=error_payload("internal_error", "An unexpected error occurred"))

class UpstreamTimeout(Exception):
    pass

async def upstream_timeout_handler(request: Request, exc: UpstreamTimeout):
    return JSONResponse(status_code=504, content=error_payload("upstream_timeout", "Upstream service timeout"))
