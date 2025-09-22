

# GranolaLite

Minimal RAG notes application with FastAPI (backend) and React + Vite (frontend).  
This document focuses only on running the project via `Makefile` (local host environment) and Docker.

---

## 1. Project Layout

```
backend/        FastAPI app, SQLite database
frontend/       React (Vite + TypeScript)
Makefile        Helper targets
docker-compose.yml
```

---

## 2. Requirements

Local (non\-Docker) development:
- Python 3.12+
- Node.js 20+
- npm

Docker development:
- Docker
- Docker Compose plugin

---

## 3. Environment Variables

Backend file: `backend/.env`
```
OPENAI_API_KEY=sk-your-key-here

# SQLite path (choose ONE form, depends on where you execute commands):
# If running commands from inside backend/:
DATABASE_URL=sqlite:///./data/app.db
# If running from repository root:
# DATABASE_URL=sqlite:///./backend/data/app.db
```

Frontend file: `frontend/.env`
```
VITE_API_BASE_URL=http://localhost:8000
```

Notes:
- Without `OPENAI_API_KEY` RAG endpoints will fail.
- The SQLite file will be created automatically if it does not exist.
- Ensure the directory `backend/data/` exists (it does in this repo).


## 4. Makefile Targets

| Target | Description |
|--------|-------------|
| `make setup` | Install frontend (npm ci) and backend (pip) deps locally |
| `make build` | Build Docker images (compose) |
| `make run` | Start services with Docker Compose (detached) |
| `make stop` | Stop Docker Compose stack |
| `make test-backend` | Run backend pytest suite |
| `make test-frontend` | Run frontend vitest suite |
| `make clean` | Stop and remove containers, volumes, local docker images, and `backend/data` |



## 5. Local Host Workflow (Non\-Docker)

1. Install dependencies:
   ```
   make setup
   ```

2. Run backend (from project root):
   ```
   make run-backend-local
   ```
   Swagger: http://localhost:8000/docs

3. Run frontend:
   ```
   make run-frontend-local
   ```
   Frontend: http://localhost:5173

4. Run tests:
   ```
   make test-backend
   make test-frontend
   ```


## 6. Docker Workflow

1. (Optional first time) Build images:
   ```
   make build
   ```

2. Start stack (backend + frontend):
   ```
   make run
   ```
   - Backend: http://localhost:8000
   - Swagger: http://localhost:8000/docs
   - Frontend: http://localhost:5173

3. Stop:
   ```
   make stop
   ```

4. Full cleanup (containers, volumes, images, local `backend/data`):
   ```
   make clean
   ```

Ensure environment variables are available to Docker. Add a `env_file` or pass them in `docker-compose.yml` if needed (e.g. `OPENAI_API_KEY`).



## 7. Testing

Backend:
```
make test-backend
```

Frontend:
```
make test-frontend
```


## 8. Sample Ingestion

# TODO

## 9. Database Path Notes

- To reset database, delete the file:
 
 `rm backend/data/app.db`
 
  Then restart backend.


