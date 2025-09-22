import pytest
from sqlalchemy.orm import Session
from backend.app.db import SessionLocal, Base, engine
from backend.app.services.rag_service import RAGService
from backend.app.services.qdrant_client import QdrantWrapper
from backend.app.services.openai_client import OpenAIClient

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    # Keep DB for inspection; in CI you can drop it:
    # Base.metadata.drop_all(bind=engine)

def test_rag_ingest_and_retrieve(monkeypatch):
    db: Session = SessionLocal()

    class FakeOpenAI(OpenAIClient):
        def embed(self, texts):
            # Return fixed-size vectors with simple encoding
            return [[float(len(t))] * 16 for t in texts]
        def chat(self, system, user):
            return "This is a test answer with [Doc(0)]."

    class FakeQdr(QdrantWrapper):
        def __init__(self):
            self.store = []
        def upsert_vectors(self, embeddings, payloads):
            ids = [str(i) for i in range(len(embeddings))]
            for i in range(len(embeddings)):
                self.store.append((embeddings[i], payloads[i], 0.9))
            return ids
        def search(self, embedding, top_k):
            # Return top_k items with decreasing score
            return [ (p, 0.9 - i*0.01) for i, (_, p, _) in enumerate(self.store[:top_k]) ]

    svc = RAGService(db, FakeOpenAI(), FakeQdr())
    doc_id, n = svc.ingest_text("src", "Doc", "text", "hello world " * 200)
    assert n > 1

    hits = svc.retrieve("What is this?")
    assert len(hits) > 0

    answer, ctx = svc.generate("What is this?", hits)
    assert "test answer" in answer.lower()
    assert len(ctx) > 0
