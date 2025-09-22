from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from typing import Any, Dict
from .logging import logger

def error_payload(code: str, message: str, details: Dict[str, Any] | None = None):
    return {"error": {"code": code, "message": message, "details": details or {}}}

async def http_exception_handler(request: Request, exc: HTTPException):
    logger.warning("http_error", status_code=exc.status_code, detail=str(exc.detail))
    return JSONResponse(status_code=exc.status_code, content=error_payload("http_error", str(exc.detail)))

async def validation_exception_handler(request: Request, exc: ValidationError):
    logger.warning("validation_error", errors=exc.errors())
    return JSONResponse(status_code=422, content=error_payload("validation_error", "Validation failed", {"errors": exc.errors()}))

async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("unhandled_exception")
    return JSONResponse(status_code=500, content=error_payload("internal_error", "An unexpected error occurred"))

class UpstreamTimeout(Exception):
    pass

async def upstream_timeout_handler(request: Request, exc: UpstreamTimeout):
    return JSONResponse(status_code=504, content=error_payload("upstream_timeout", "Upstream service timeout"))
