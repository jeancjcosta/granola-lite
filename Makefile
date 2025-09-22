SHELL := /bin/bash

.PHONY: setup build run stop test lint format ingest clean

setup:
	# Frontend
	cd frontend && npm ci
	# Backend
	cd backend && pip install --upgrade pip && pip install -r requirements.txt

build:
	docker compose build

run:
	docker compose up -d

stop:
	docker compose down

test-backend:
	pytest -q

test-frontend:
	cd frontend && npm test -- --watch=false

lint:
	cd backend && ruff check . && mypy app
	cd backend && black --check . && isort --check-only .
	cd frontend && npm run lint

format:
	cd backend && ruff check --fix . && isort . && black .
	cd frontend && npm run format

ingest:
	# sample ingestion
	curl -X POST http://localhost:8000/api/v1/rag/ingest \
	  -H "Content-Type: application/json" \
	  -d @sample_ingest.json

clean:
	docker compose down --volumes --rmi local
	rm -rf backend/data || true

run-backend-local:
	cd backend && uvicorn app.main:app --reload --port 8000

run-frontend-local:
	cd frontend && npm run dev