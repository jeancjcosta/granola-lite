from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict
from fastapi import UploadFile, File, Form

class HealthResponse(BaseModel):
    status: str = "ok"

class NoteCreate(BaseModel):
    title: str = Field(..., examples=["Shopping list"])
    content: str = Field(..., examples=["Milk, eggs, bread"])

class NoteUpdate(BaseModel):
    title: Optional[str] = Field(None, examples=["Updated title"])
    content: Optional[str] = Field(None, examples=["Updated content"])

class NoteOut(BaseModel):
    id: int
    title: str
    content: str

class IngestRequest(BaseModel):
    source: str = Field(..., examples=["notes.md", "manual.txt"])
    title: str = Field(..., examples=["Engineering handbook"])
    content_type: str = Field(..., pattern="^(text|markdown)$", examples=["markdown"])
    text: str = Field(..., description="Raw text or markdown")

class IngestResponse(BaseModel):
    document_id: int
    chunks: int

class AskRequest(BaseModel):
    question: str = Field(..., examples=["What are the deployment steps?"])
    audio: UploadFile = Field(None, examples=["An recorded audio webm"])
    top_k: Optional[int] = Field(None, description="Override default top_k")

class RetrievalChunk(BaseModel):
    document_id: int
    title: str
    source: str
    chunk_index: int
    score: float

class AskResponse(BaseModel):
    answer: str
    citations: List[RetrievalChunk]
    retrieval: Dict[str, Any] = Field(
        description="Diagnostics: top_k, threshold, raw_scores"
    )
