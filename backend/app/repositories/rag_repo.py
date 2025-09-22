from sqlalchemy.orm import Session
from ..models import Document, Chunk
from typing import List
from hashlib import sha256

def create_document(db: Session, source: str, title: str, content_type: str) -> Document:
    doc = Document(source=source, title=title, content_type=content_type)
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc

def upsert_chunk(db: Session, document_id: int, chunk_index: int, text: str, vector_id: str) -> Chunk:
    h = sha256(text.encode("utf-8")).hexdigest()
    ch = Chunk(document_id=document_id, chunk_index=chunk_index, text=text, hash=h, vector_id=vector_id)
    db.add(ch)
    db.commit()
    db.refresh(ch)
    return ch

def list_chunks_by_doc(db: Session, document_id: int) -> List[Chunk]:
    return db.query(Chunk).filter(Chunk.document_id == document_id).order_by(Chunk.chunk_index).all()
