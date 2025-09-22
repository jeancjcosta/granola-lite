from fastapi import Request, APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
from io import BytesIO
import httpx
import re

from ..deps import get_db
from ..logging import logger
from ..schemas import IngestRequest, IngestResponse, AskResponse, RetrievalChunk
from ..services.openai_client import OpenAIClient
from ..services.qdrant_client import QdrantWrapper
from ..services.rag_service import RAGService
from ..settings import settings
from ..errors import BadRequestError, TranscriptionError

router = APIRouter(prefix="/rag", tags=["rag"])

def get_service(db: Session = Depends(get_db)) -> RAGService:
    oai = OpenAIClient()
    qdr = QdrantWrapper(url=settings.qdrant_url, vector_size=1536)
    return RAGService(db, oai, qdr)

def is_voice_placeholder(text: str) -> bool:
    return bool(re.match(r"\[voice\]\s*\(audio recorded.*\)", text.strip(), re.IGNORECASE))

def transcribe_webm_audio(audio_bytes: bytes, filename: str = "recording.webm") -> Optional[str]:
    headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
    files = {"file": (filename, BytesIO(audio_bytes), "audio/webm")}
    data = {"model": "whisper-1"}
    try:
        resp = httpx.post(
            f"{settings.openai_base_url}/audio/transcriptions",
            headers=headers,
            data=data,
            files=files,
            timeout=30.0,
        )
        resp.raise_for_status()
        return resp.json().get("text")
    except httpx.HTTPError as e:
        logger.error("transcription_failed", error=str(e))
        return None

@router.post("/ingest", response_model=IngestResponse, summary="Ingest plain text or markdown")
def ingest(payload: IngestRequest, svc: RAGService = Depends(get_service)):
    doc_id, count = svc.ingest_text(payload.source, payload.title, payload.content_type, payload.text)
    return IngestResponse(document_id=doc_id, chunks=count)

@router.post("/ask", response_model=AskResponse, summary="Ask a question with RAG")
async def ask(
    request: Request,
    question: Optional[str] = Form(default=None),
    top_k: Optional[int] = Form(default=None),
    audio: Optional[UploadFile] = File(default=None),
    svc: RAGService = Depends(get_service),
):
    """
    Suporta:
    - application/json: {"question": "...", "top_k": 5}
    - multipart/form-data: campos + arquivo de áudio (campo 'audio')
    """
    query_text: Optional[str] = None

    # JSON puro (sem multipart)
    if (
        audio is None
        and (question is None)
        and request.headers.get("content-type", "").startswith("application/json")
    ):
        try:
            data = await request.json()
        except Exception:
            raise BadRequestError("Invalid JSON body.")
        question = data.get("question") or None
        top_k = data.get("top_k") or top_k

    # Áudio enviado
    if audio is not None:
        try:
            raw = await audio.read()
            if not raw:
                raise BadRequestError("Empty audio.")
            transcript = transcribe_webm_audio(raw, filename=audio.filename or "recording.webm")
            if not transcript:
                raise TranscriptionError()
            query_text = transcript
        finally:
            await audio.close()
    elif question:
        query_text = question.strip()
    else:
        raise BadRequestError("Provide `question` or `audio`.")

    if not query_text:
        raise BadRequestError("Empty query text after processing.")

    k = top_k or settings.retrieval_top_k
    hits = svc.retrieve(query_text, top_k=k)
    answer, contexts = svc.generate(query_text, hits)

    citations = [
        RetrievalChunk(
            title=c["title"],
            source=c["type"],
            chunk_index=c["chunk_index"],
            score=float(c["score"]),
        )
        for c in contexts
    ]

    diagnostics = {
        "top_k": k,
        "threshold": settings.retrieval_score_threshold,
        "hit_count": len(hits),
        "kept": len(contexts),
        "scores": [float(s) for _, s in hits],
    }

    return AskResponse(answer=answer, citations=citations, retrieval=diagnostics)
