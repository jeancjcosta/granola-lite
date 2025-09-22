# Architecture and data flow

## High-level architecture

### Frontend (React + TypeScript + Vite):
- Pages for search, ingestion, and settings.
- React Query for server state, accessible components, keyboard navigation, and toasts.
- Typed API client with retries and centralized error handling.

### Backend (FastAPI, Python 3.12):
- REST endpoints for health, ingestion, search (RAG), documents listing, and settings.
- Pydantic Settings for configuration; structured logging with correlation IDs.
- RAG pipeline: chunk, embed, store, retrieve, generate with citations.

### RAG pipeline:
- Ingestion accepts text/markdown, chunks with overlap, embeds via OpenAI, stores vectors in Qdrant and metadata in SQLite.
- Retrieval with Cosine top-k + score threshold.
- Generation with grounded prompt and explicit instruction to cite sources and avoid fabrication.
- Database and vector store:
- SQLite for metadata (documents, chunks, ingestion jobs, audit).
- Qdrant for vectors, containerized.

## Request lifecycle
### User query (search)
- Frontend: User submits a query; client sends POST /search with the query and optional filters.
- Backend:
- Generates query embedding.
- KNN search in Qdrant (top-k, threshold).
- Optional rerank step (skipped by default).
- Assembles a system prompt + retrieved context + user query.
- Calls OpenAI Chat Completions with retries and timeout.
- Returns JSON: answer text, citations, retrieval diagnostics.
- Frontend: Renders answer, highlights citations, exposes diagnostics and retry.

### Document ingestion - Not complete yet
- Frontend: User uploads text/markdown or pastes content; POST /ingest with metadata.
- Backend:
- Validates size/type; creates ingestion job record.
- Splits into chunks, deduplicates via content hash.
- Embeds chunks; upserts into Qdrant with metadata; saves metadata rows in SQLite.
- Updates job status; emits logs and metrics.
- Frontend: Shows status; lists ingested documents with pagination.

### Bottlenecks and mitigations
- Embedding throughput:
- Mitigation: batch embeddings; backoff/retries; circuit-breaker on persistent failures.
- LLM latency/cost:
- Mitigation: cache results by normalized query + corpus hash; stream responses (future); limit context size.
- Vector search latency:
- Mitigation: tune top-k and threshold; use HNSW config; index filters; colocate backend and Qdrant.
- Ingestion spikes:
- Mitigation: background job queue (future); rate limits; chunk size tuning; batching.
- SQLite contention:
- Mitigation: short-lived transactions; WAL mode; migrate to Postgres for higher concurrency.