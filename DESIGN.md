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

### Production readiness and roadmaps
### Must-have improvements
- AuthN/Z: OAuth or OIDC + JWT; role-based access control on ingestion and search.
- Database: Migrate to Postgres; use Alembic migrations; WAL settings and proper indices.
- Vectors: Postgres + pgvector for simplicity, or managed vector DB for high scale.
- Observability: OpenTelemetry tracing (frontend and backend), structured logs, metrics (Prometheus), dashboards (Grafana).
- Secrets: Managed secret store (e.g., AWS Secrets Manager); no .env in CI/CD.
- Scaling: Stateless API behind load balancer; horizontal autoscaling; sticky-less sessions.
- Caching: Result cache (e.g., Redis) keyed by normalized query + corpus hash; CDN for frontend.
- Rate limiting and WAF: Protect LLM endpoints; bot mitigation.
- Job queue: Background ingestion and re-embedding (Celery/RQ + Redis).
- LLMOps: Prompt/version control, offline evals, guardrails, cost telemetry, canary deploys for model changes.
- Data governance: PII redaction, prompt/response logging with redaction, retention policies, backups and restores (vectors + DB).
- Testing: E2E tests, load tests, contract tests; blue/green or canary deployments.
### Roadmaps
- Small number of users (single VM):
- Infra: Nginx reverse proxy, Dockerized backend, Postgres + pgvector on same VM, Qdrant optional (prefer pgvector for simplicity).
- Ops: Daily backups (pg_dump), systemd services or compose; basic metrics with node_exporter + Prometheus.
- Scaling: Vertical first; tune top-k and caching.
- High number of users (scalable):
- Infra: Managed Postgres, managed vector DB (Pinecone), API behind autoscaling group or K8s, CDN for frontend.
- Data plane: Redis for cache and queues; background workers for ingestion and re-embedding.
- Observability: OpenTelemetry end-to-end; SLOs, alerts; distributed tracing (Datadog).
- Delivery: CI/CD with blue/green; feature flags; config-by-env; rate limiting at edge.
- Resilience: Circuit breakers, timeouts, retries tuned; fallback models; bulkhead isolation for LLM calls
