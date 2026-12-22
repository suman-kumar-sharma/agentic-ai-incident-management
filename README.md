# Agentic AI Incident Management

A model-powered, local-first agentic incident intelligence platform. LangGraph coordinates LLM-powered planning, diagnosis and resolution agents. Ollama provides chat and embeddings; Qdrant stores runbook vectors; FastAPI exposes APIs; React provides the operations console.

## Architecture and prerequisites

- Python 3.11+
- Node.js 20+
- Docker Desktop / Docker Engine
- Ollama-compatible local model runtime
- Recommended: 16 GB RAM for an 8B quantized model; larger models require more resources.

## Start locally

### Option A — Docker Compose

```bash
cp .env.example .env
docker compose up -d qdrant ollama
docker compose exec ollama ollama pull llama3.1:8b
docker compose exec ollama ollama pull nomic-embed-text
docker compose up --build
```

Open dashboard at http://localhost:5173 and API docs at http://localhost:8000/docs.

### Option B — Run API and UI separately

1. Start Ollama and Qdrant.
2. Copy `.env.example` to `.env`.
3. Pull models: `ollama pull llama3.1:8b` and `ollama pull nomic-embed-text`.
4. Install Python dependencies: `pip install -r requirements.txt`.
5. Run API: `uvicorn app.main:app --reload`.
6. Run UI: `cd frontend && npm install && npm run dev`.

## Add runbooks to RAG

Use the Knowledge Ingestion API to upload PDF, Markdown or TXT files:

`POST /knowledge/ingest` (multipart field: `file`).

Synthetic runbooks are in `docs/runbooks/`. They can be uploaded through Swagger UI. Then submit an incident to invoke model-powered retrieval and reasoning.

## Evaluate

`python -m evaluation.run_eval` runs the ten-task set against the configured local model. Unlike the deterministic baseline, this evaluation requires Ollama and Qdrant. The report records task success and latency; local model cost is reported as not applicable rather than falsely claiming zero cost.

## Safety

This is an evaluation/demo environment with synthetic data. The agents recommend actions but never execute production remediation. Approval is simulated. Do not connect production credentials, real customer data or operational systems without security, privacy and reliability reviews.

## Known engineering scope

The current RAG implementation uses dense vector retrieval and similarity thresholding. Hybrid search, reranking, tenant isolation, durable workflow checkpoints, authentication/RBAC, full OpenTelemetry instrumentation and automated prompt-injection tests remain hardening milestones. Do not represent these as implemented until verified.
