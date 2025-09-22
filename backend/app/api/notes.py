from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..deps import get_db
from ..schemas import NoteOut, NoteCreate, NoteUpdate
from ..repositories import notes_repo
from ..services.openai_client import OpenAIClient
from ..services.qdrant_client import QdrantWrapper
from ..services.chunking import chunk_text
from ..settings import settings
from ..logging import logger

router = APIRouter(prefix="/notes", tags=["notes"])

MAX_CHARS = 2000
OVERLAP = 400

def get_vector_clients() -> tuple[OpenAIClient, QdrantWrapper]:
    oai = OpenAIClient()
    qdr = QdrantWrapper(url=settings.qdrant_url, vector_size=1536)
    return oai, qdr

def _index_note(note_id: int, title: str, content: str):
    oai, qdr = get_vector_clients()
    full_text = f"{title}\n\n{content or ''}".strip()
    if not full_text:
        logger.warning("note_empty_text_skip_index", note_id=note_id)
        return
    chunks = chunk_text(full_text, max_chars=MAX_CHARS, overlap=OVERLAP)
    embeddings = oai.embed(chunks)
    payloads = []
    for i, ch in enumerate(chunks):
        payloads.append({
            "type": "note",
            "note_id": note_id,
            "title": title,
            "chunk_index": i,
            "text": ch,
        })
    qdr.upsert_vectors(embeddings=embeddings, payloads=payloads)
    logger.info("note_chunks_indexed", note_id=note_id, chunks=len(chunks))

@router.get("", response_model=List[NoteOut])
def list_notes(db: Session = Depends(get_db)):
    return notes_repo.list_notes(db)

@router.post("", response_model=NoteOut, status_code=201)
def create_note(payload: NoteCreate, db: Session = Depends(get_db)):
    note = notes_repo.create_note(db, payload.title, payload.content)
    try:
        _index_note(note.id, note.title, note.content or "")
    except Exception as e:
        logger.error("note_vector_index_failed", note_id=note.id, error=str(e))
    return note

@router.put("/{note_id}", response_model=NoteOut)
def update_note(note_id: int, payload: NoteUpdate, db: Session = Depends(get_db)):
    note = notes_repo.get_note(db, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note = notes_repo.update_note(db, note, payload.title, payload.content)
    try:
        # Atenção: não removemos embeddings antigos; pode gerar duplicados.
        _index_note(note.id, note.title, note.content or "")
    except Exception as e:
        logger.error("note_vector_reindex_failed", note_id=note.id, error=str(e))
    return note

@router.delete("/{note_id}", status_code=204)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = notes_repo.get_note(db, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    notes_repo.delete_note(db, note)
    # TODO: remove associated vectors
    return