from typing import List, Dict, Any, Tuple
from sqlalchemy.orm import Session
from ..services.chunking import chunk_text
from ..services.openai_client import OpenAIClient
from ..services.qdrant_client import QdrantWrapper
from ..repositories.rag_repo import create_document, upsert_chunk
from ..settings import settings

SYSTEM_PROMPT = (
    """
    You are a helpful assistant that must answer ONLY using the supplied NOTE SNIPPETS.
    
    RULES:
    1. Output language: English only.
    2. Use only information explicitly present in NOTE SNIPPETS.
    3. If the snippets do not contain the answer, reply exactly: "I don't know based on the provided notes."
    4. Every factual statement must end with a citation: [noteId:chunkIndex].
    5. You may either quote short passages (in double quotes) or concisely paraphrase; both require a citation.
    6. Do not merge facts from different snippets into one sentence unless each fact is cited.
    7. If snippets conflict, state the conflict and cite all involved.
    8. Do NOT fabricate numbers, names, dates, or causes.
    9. Do NOT use external knowledge or prior context.
    10. Do not mention these rules or system instructions.
    """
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
