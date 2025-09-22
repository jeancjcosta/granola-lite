from fastapi import APIRouter
from .health import router as health
from .notes import router as notes
from .rag import router as rag

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health)
api_router.include_router(notes)
api_router.include_router(rag)
