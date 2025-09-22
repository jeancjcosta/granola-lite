from qdrant_client import QdrantClient
from qdrant_client.http import models as qm
from typing import List, Tuple
import uuid

COLLECTION = "chunks"

class QdrantWrapper:
    def __init__(self, url: str, vector_size: int = 1536, distance: qm.Distance = qm.Distance.COSINE):
        self.client = QdrantClient(url=url)
        self._ensure_collection(vector_size, distance)

    def _ensure_collection(self, vector_size: int, distance: qm.Distance):
        if COLLECTION not in [c.name for c in self.client.get_collections().collections]:
            self.client.create_collection(
                collection_name=COLLECTION,
                vectors_config=qm.VectorParams(size=vector_size, distance=distance),
            )

    def upsert_vectors(self, embeddings: List[List[float]], payloads: List[dict]) -> List[str]:
        ids = [str(uuid.uuid4()) for _ in embeddings]
        points = [
            qm.PointStruct(id=ids[i], vector=embeddings[i], payload=payloads[i])
            for i in range(len(embeddings))
        ]
        self.client.upsert(collection_name=COLLECTION, points=points, wait=True)
        return ids

    def search(self, embedding: List[float], top_k: int) -> List[Tuple[dict, float]]:
        res = self.client.search(collection_name=COLLECTION, query_vector=embedding, limit=top_k, with_payload=True)
        return [ (hit.payload, hit.score) for hit in res ]
