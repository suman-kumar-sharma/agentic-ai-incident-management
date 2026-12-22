# Agentic AI Incident Management

A local-first, model-powered incident intelligence platform. LangGraph coordinates LLM-powered planning, diagnosis and resolution agents. Ollama provides local chat and embeddings; Qdrant stores runbook vectors; PostgreSQL persists incidents, approval decisions and audit events; FastAPI exposes APIs; React provides the operations console.

> This guide is written for Windows 11, 16 GB RAM and CPU-only local inference. Follow the steps in order. PostgreSQL and Ollama run natively on Windows; Docker runs Qdrant, the API and the frontend.

## 1. Architecture

```text
Browser (React :5173)
        |
        v
FastAPI container (:8000)
        |
        v
LangGraph: Planner -> Diagnostic Agent -> Resolution Agent
        |                         |
        |                         +--> Ollama chat model (Windows host :11434)
        |
        +--> RAG retrieval -> Ollama embeddings -> Qdrant (:6333)
        |
        +--> PostgreSQL (Windows host :5432)
             incidents / approvals / audit events
```

## 2. Prerequisites

Install these before starting:

1. **Git for Windows** — https://git-scm.com/download/win
2. **Python 3.11 or newer** — https://www.python.org/downloads/windows/ (enable “Add Python to PATH”).
3. **Node.js 20 or newer (LTS recommended)** — https://nodejs.org/
4. **Docker Desktop for Windows** — https://www.docker.com/products/docker-desktop/ . Start Docker Desktop and wait until it reports that the engine is running.
5. **PostgreSQL 15 or newer** — https://www.postgresql.org/download/windows/ . Remember the password selected for the `postgres` user and keep the default port `5432`, unless you intentionally use another port.
6. **Ollama for Windows** — https://ollama.com/download/windows

Verify the installations in PowerShell:

```powershell
git --version
python --version
node --version
npm --version
docker --version
docker compose version
ollama --version
```

If a command is not found, finish the installation and reopen PowerShell.

## 3. Get the project

Open PowerShell and clone the repository:

```powershell
git clone https://github.com/suman-kumar-sharma/agentic-ai-incident-management.git
Set-Location agentic-ai-incident-management
```

If you already cloned it earlier:

```powershell
Set-Location path\to\agentic-ai-incident-management
git pull
```

## 4. Create the PostgreSQL database

### Option A: pgAdmin

1. Open pgAdmin and connect to your local PostgreSQL server.
2. Right-click **Databases** → **Create** → **Database**.
3. Set the database name to `incident_intelligence`.
4. Set owner to `postgres` (or the database user you plan to use).
5. Save.

### Option B: SQL

Open Query Tool connected to your server and execute:

```sql
CREATE DATABASE incident_intelligence;
```

The application creates its initial tables on first use in local development. Tables include incidents, audit events and pending approvals.

## 5. Install and download local AI models

Ollama runs directly on Windows; it is not started by Docker Compose.

Open PowerShell:

```powershell
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
ollama list
```

- `qwen2.5:3b`: chat and agent reasoning model.
- `nomic-embed-text`: embedding model used to vectorize runbook passages and incident queries.

Confirm Ollama is responding:

```powershell
Invoke-RestMethod http://localhost:11434/api/tags
```

Keep Ollama running. If it is not already running as a background application, start it with:

```powershell
ollama serve
```

The 3B model is selected as a practical CPU-only starting point for a 16 GB machine. Inference speed depends on your CPU and available memory. Do not load multiple large models concurrently.

## 6. Configure the application environment

From the repository root:

```powershell
Copy-Item .env.example .env
notepad .env
```

Update the PostgreSQL connection string to use the password and username you configured. Example:

```dotenv
DATABASE_URL=postgresql+psycopg://postgres:YOUR_POSTGRES_PASSWORD@host.docker.internal:5432/incident_intelligence
OLLAMA_BASE_URL=http://host.docker.internal:11434
QDRANT_URL=http://qdrant:6333
OLLAMA_CHAT_MODEL=qwen2.5:3b
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
```

Replace `YOUR_POSTGRES_PASSWORD` with your actual password. If your password contains special URL characters (for example `@`, `/`, `#` or `%`), URL-encode the password before placing it in the connection string.

**Important:** `.env` contains local credentials. Never commit it to GitHub or share it publicly. Commit only `.env.example`.

## 7. Start Qdrant, API and frontend with Docker

Make sure Docker Desktop is running. From the repository root:

```powershell
docker compose up -d qdrant
docker compose up --build -d api frontend
```

Check container status:

```powershell
docker compose ps
```

View API logs:

```powershell
docker compose logs -f api
```

View Qdrant logs:

```powershell
docker compose logs -f qdrant
```

The API container connects to Windows-hosted PostgreSQL and Ollama through `host.docker.internal`. Qdrant is reached over the Docker Compose network using the service name `qdrant`.

## 8. Verify that all dependencies are healthy

Open these URLs in your browser:

| Component | URL |
|---|---|
| React dashboard | http://localhost:5173 |
| FastAPI Swagger docs | http://localhost:8000/docs |
| API health | http://localhost:8000/health |
| Qdrant dashboard | http://localhost:6333/dashboard |

The health endpoint should report `ok` for PostgreSQL, Qdrant and Ollama. If it reports `degraded`, inspect the component values and the troubleshooting section below.

## 9. Index runbooks into the RAG knowledge base

The AI cannot retrieve your runbook content until you ingest it into Qdrant.

1. Open http://localhost:8000/docs.
2. Expand `POST /knowledge/ingest`.
3. Select **Try it out**.
4. Choose a PDF, Markdown (`.md`) or text (`.txt`) runbook.
5. Use the multipart field named `file`.
6. Execute the request and confirm that `chunks_indexed` is greater than zero.

Start with the sample runbooks in `docs/runbooks/`:
- `payment-service.md`
- `inventory-service.md`

Upload each file separately. The current ingestion endpoint accepts files up to 15 MB.

To test retrieval, use `POST /knowledge/search` in Swagger with:

```json
{
  "query": "Payment gateway requests are timing out. What should be investigated?"
}
```

The response should contain matching passages, source names and similarity scores. If no results are returned, check that ingestion succeeded and that the query is related to the indexed runbooks.

## 10. Run an incident analysis

Use `POST /incidents/analyze` in Swagger UI. Example request:

```json
{
  "incident_id": "INC-DEMO-001",
  "service": "payment-service",
  "summary": "Elevated payment failures after a deployment",
  "severity": "high",
  "logs": [
    "ERROR payment gateway timeout",
    "WARN retry queue growing"
  ],
  "metrics": {
    "error_rate": 0.18,
    "p95_latency_ms": 1800,
    "cpu": 72
  }
}
```

The workflow calls the configured local model for planning, diagnosis and resolution drafting. It also retrieves related runbook passages from Qdrant and persists the incident in PostgreSQL.

A high-risk or state-changing proposed action should require human approval. The approval endpoint records a decision only; it does not execute infrastructure changes.

## 11. Review approval and incident memory

If the analysis response says `approval_status: pending`, use:

`POST /approvals/INC-DEMO-001`

Example body:

```json
{
  "approved": false,
  "reviewer": "local-reviewer",
  "comment": "Rejecting the proposed action for this demonstration."
}
```

Read the stored incident:

`GET /memory/INC-DEMO-001`

Approval and audit records are persisted in PostgreSQL.

## 12. Stop and restart the application

Stop containers but preserve Qdrant data:

```powershell
docker compose down
```

Start again:

```powershell
docker compose up -d qdrant
docker compose up -d api frontend
```

To stop and delete the Qdrant Docker volume as well (this deletes indexed vector data):

```powershell
docker compose down -v
```

Do not use `down -v` unless you intentionally want to remove the Qdrant data volume. PostgreSQL data is stored by your local PostgreSQL installation and is not removed by this Docker command.

## 13. Run tests

Backend unit tests are designed to mock model and retrieval calls:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pytest -q
```

If PowerShell blocks virtual-environment activation, use this for the current terminal session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Frontend production build:

```powershell
Set-Location frontend
npm install
npm run build
Set-Location ..
```

The model-backed evaluation command `python -m evaluation.run_eval` requires working Ollama and Qdrant services and indexed runbooks. Run it only after completing the setup above. Record the model tag, CPU, memory use and latency with the evaluation output.

## 14. Troubleshooting

### API health says PostgreSQL unavailable

- Confirm the PostgreSQL Windows service is running.
- Confirm the database `incident_intelligence` exists.
- Check username, password and port in `DATABASE_URL`.
- From the API container, the host must be `host.docker.internal`, not `localhost`.
- If PostgreSQL uses a non-default port, update the connection string.

### API health says Ollama unavailable

- Run `ollama list` on Windows.
- Confirm `Invoke-RestMethod http://localhost:11434/api/tags` succeeds on Windows.
- In the container configuration, use `OLLAMA_BASE_URL=http://host.docker.internal:11434`.
- Restart the API after editing `.env`: `docker compose up -d --force-recreate api`.

### API health says Qdrant unavailable

- Run `docker compose ps` and confirm the Qdrant container is healthy/running.
- Check `docker compose logs qdrant`.
- The API container must use `QDRANT_URL=http://qdrant:6333`; do not use `localhost` from inside the API container.

### Model response is slow

- CPU-only inference can take time, especially on the first request while the model loads.
- Keep other memory-intensive applications closed.
- Confirm the 3B model is installed using `ollama list`.
- Avoid running multiple chat models at once.

### Port already in use

Check whether ports `5432`, `6333`, `8000`, `11434` or `5173` are occupied. Stop the conflicting service or change its port and corresponding configuration.

### Runbook retrieval returns no results

- Confirm the ingestion endpoint returned a positive `chunks_indexed` count.
- Confirm the Qdrant collection is present in the dashboard.
- Try a query using terms and concepts found in the uploaded runbook.

## 15. API overview

- `GET /health` — reports PostgreSQL, Qdrant and Ollama dependency status.
- `POST /incidents/analyze` — invokes the model-backed LangGraph workflow.
- `POST /knowledge/ingest` — chunks and indexes PDF, Markdown and TXT runbooks.
- `POST /knowledge/search` — retrieves matching runbook passages.
- `POST /approvals/{incident_id}` — persists a human approval/rejection decision.
- `GET /memory/{incident_id}` — reads persisted incident memory.

## 16. Safety and current engineering scope

This is a synthetic-data evaluation/demo environment. Agents recommend actions but never execute production remediation. Approval decisions are persisted in PostgreSQL; approval is not an authorization to execute infrastructure changes.

The current RAG path uses dense vector retrieval and a similarity threshold. Hybrid retrieval, reranking, document lifecycle/versioning, tenant isolation, API authentication/RBAC, durable LangGraph checkpoint/resume, Alembic migrations, full OpenTelemetry instrumentation and automated prompt-injection tests remain hardening milestones. Do not represent these as implemented until verified.

CI runs isolated backend unit tests and a frontend build. A successful local setup and passing unit tests do not by themselves establish production readiness.
