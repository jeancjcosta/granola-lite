from typing import List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from ..services.chunking import chunk_text
from ..services.openai_client import OpenAIClient
from ..services.qdrant_client import QdrantWrapper
from ..repositories.rag_repo import create_document, upsert_chunk
from ..settings import settings

SYSTEM_PROMPT = (
    "You are a helpful assistant. Use the provided CONTEXT to answer. "
    "Cite sources as [title(chunk_index)] for each claim. If the context is insufficient, say so."
)

def build_user_prompt(question: str, contexts: List[Dict[str, Any]]) -> str:
    parts = []
    for c in contexts:
        parts.append(
            f"[{c['title']}#{c['chunk_index']}] {c['text']}"
        )
    ctx = "\n\n".join(parts) if parts else "(no context)"
    return f"CONTEXT:\n{ctx}\n\nQUESTION:\n{question}\n\nGUIDANCE:\n- Answer concisely.\n- Include citations like [title(chunk_index)].\n- Do not fabricate."

class RAGService:
    def __init__(self, db: Session, oai: OpenAIClient, qdr: QdrantWrapper):
        self.db = db
        self.oai = oai
        self.qdr = qdr

    def ingest_text(self, source: str, title: str, content_type: str, text: str) -> Tuple[int, int]:
        doc = create_document(self.db, source=source, title=title, content_type=content_type)
        chunks = chunk_text(text, max_chars=2000, overlap=400)
        embeddings = self.oai.embed(chunks)
        payloads = []
        for i, ch in enumerate(chunks):
            payloads.append({
                "document_id": doc.id,
                "title": title,
                "source": source,
                "chunk_index": i,
                "text": ch,
            })
        ids = self.qdr.upsert_vectors(embeddings, payloads)
        for i, ch in enumerate(chunks):
            upsert_chunk(self.db, document_id=doc.id, chunk_index=i, text=ch, vector_id=ids[i])
        return doc.id, len(chunks)

    def retrieve(self, question: str, top_k: int | None = None) -> List[Tuple[Dict[str, Any], float]]:
        topk = top_k or settings.retrieval_top_k
        q_embed = self.oai.embed([question])[0]
        hits = self.qdr.search(q_embed, topk)
        return hits

    def generate(self, question: str, hits: List[Tuple[Dict[str, Any], float]]) -> Tuple[str, List[Dict[str, Any]]]:
        # Filter by score threshold
        filtered = []
        for payload, score in hits:
            if score >= settings.retrieval_score_threshold:
                filtered.append({"score": score, **payload})

        # Optional lightweight rerank: keep order by score (already good)
        contexts = sorted(filtered, key=lambda x: x["score"], reverse=True)

        user_prompt = build_user_prompt(question, contexts)
        answer = self.oai.chat(SYSTEM_PROMPT, user_prompt)
        return answer, contexts
