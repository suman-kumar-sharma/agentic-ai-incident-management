# Agentic AI Incident Management

A local-first, model-powered incident intelligence platform. LangGraph coordinates LLM-powered planning, diagnosis and resolution agents. Ollama provides local chat and embeddings; Qdrant stores runbook vectors; PostgreSQL persists incidents, approval decisions and audit events; FastAPI exposes APIs; React provides the operations console.

## Architecture

```text
React Operations Console
        |
     FastAPI
        |
   LangGraph workflow
    /      |       \
Planner  Diagnosis  Resolution
           |
     Evidence tools
           |
   Ollama chat model
           |
  RAG retrieval pipeline
           |
 Ollama embeddings -> Qdrant
           
PostgreSQL <- incident memory / approval queue / audit events
```

## Local prerequisites

- Windows 11
- Python 3.11+
- Node.js 20+
- Docker Desktop (for Qdrant and the API/frontend containers)
- Ollama installed natively on Windows
- PostgreSQL installed locally on Windows
- 16 GB RAM baseline; CPU inference is supported

## Model profile

Default local profile:
- Chat: `qwen2.5:3b`
- Embeddings: `nomic-embed-text`

The 3B chat model is a CPU-friendly starting point. Actual latency depends on CPU, available RAM, quantization and concurrent workloads.

## Configure PostgreSQL

Create a local database using pgAdmin or psql:

```sql
CREATE DATABASE incident_intelligence;
```

The example configuration uses PostgreSQL user `postgres`, password `postgres`, and port `5432`. Change `DATABASE_URL` in `.env` to match your local PostgreSQL username and password. The API container reaches Windows-hosted PostgreSQL through `host.docker.internal`.

Example:

```dotenv
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@host.docker.internal:5432/incident_intelligence
```

Do not commit real credentials. Keep `.env` local.

## Start locally (PowerShell)

1. Install Ollama for Windows from https://ollama.com/download/windows.
2. Pull the models:

```powershell
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

3. Copy environment configuration and update PostgreSQL credentials:

```powershell
Copy-Item .env.example .env
```

4. Start Qdrant, API and frontend:

```powershell
docker compose up -d qdrant
docker compose up --build -d api frontend
```

Open:
- Dashboard: http://localhost:5173
- API documentation: http://localhost:8000/docs
- Qdrant dashboard: http://localhost:6333/dashboard

The API creates the initial PostgreSQL tables on first use for local development. Schema migrations with Alembic are a production-hardening follow-up; do not use automatic `create_all` as a production migration strategy.

## Add runbooks to RAG

Upload PDF, Markdown or TXT files through:
- `POST /knowledge/ingest` (multipart field: `file`)
- `POST /knowledge/search` with JSON `{"query":"..." }`

Synthetic runbooks are in `docs/runbooks/`. Upload them through Swagger UI before evaluating incidents.

## API overview

- `GET /health` — reports PostgreSQL, Qdrant and Ollama dependency status.
- `POST /incidents/analyze` — invokes the model-backed LangGraph workflow.
- `POST /knowledge/ingest` — chunks and indexes supported runbooks.
- `POST /knowledge/search` — retrieves matching runbook passages.
- `POST /approvals/{incident_id}` — persists a human approval/rejection decision.
- `GET /memory/{incident_id}` — reads persisted incident memory.

## Evaluate

`python -m evaluation.run_eval` runs the ten-task evaluation against the configured local model and Qdrant knowledge base. It requires both services and indexed runbooks. Capture the model tag, CPU, memory, latency and evaluation output when reporting results.

## Safety and current scope

This is a synthetic-data evaluation/demo environment. Agents recommend actions but never execute production remediation. Approval decisions are now persisted in PostgreSQL; approval is not an authorization to execute infrastructure changes.

The current RAG path uses dense vector retrieval and a similarity threshold. Hybrid retrieval, reranking, document lifecycle/versioning, tenant isolation, API authentication/RBAC, durable LangGraph checkpoint/resume, Alembic migrations, full OpenTelemetry instrumentation and automated prompt-injection tests remain hardening milestones. Do not represent these as implemented until verified.

## Development quality

CI runs isolated backend unit tests and a frontend build. Model-backed integration tests require local Ollama and Qdrant and should be run separately in an environment with those dependencies available.
