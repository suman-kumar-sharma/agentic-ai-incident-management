# Agentic AI Incident Management

A local-first multi-agent capstone for investigating synthetic production incidents. It demonstrates a LangGraph orchestrator-worker workflow, explicit tools, short- and long-term memory, runbook retrieval, human approval for high-risk remediation, failure handling, evaluation, and local traces.

## Quick start

Requirements: Python 3.11+ and Node.js 20+.

### 1. Start the API

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

### 2. Start the React dashboard

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

### 3. Run demo, tests and evaluation

```bash
# from repository root, with API running
python scripts/demo.py

# evaluation (does not require API server)
python -m evaluation.run_eval

# tests
pytest
```

The initial implementation is deterministic and runs locally without an LLM API key. This makes the demo reproducible and safe. It does not contact production systems; remediation is simulated only.

## API

- `POST /incidents/analyze`: orchestrate diagnosis and recommendation.
- `POST /approvals/{incident_id}`: approve/reject a high-risk mock action.
- `GET /memory/{incident_id}`: retrieve episodic memory.
- `GET /health`: health check.

## Architecture

1. Orchestrator creates a plan and coordinates specialist agents.
2. Diagnostic Agent invokes log-search and metrics-inspection tools.
3. Resolution Agent retrieves a service runbook and recommends a response.
4. High/critical incidents pause for human approval.
5. SQLite stores incident memory and audit events.
6. JSONL traces capture workflow events.
7. A 10-task harness reports success, latency, and estimated cost.

See [architecture](docs/architecture.md), [governance](docs/governance.md), [demo script](docs/demo-script.md), and [evaluation](evaluation/README.md).

## Safety boundary

All inputs are synthetic. The demo never executes real restarts, rollbacks, or infrastructure changes. Do not add company logs, customer data, credentials, or internal runbooks.

## Evidence checklist

- [ ] Run the 10-task evaluation and retain the generated report.
- [ ] Capture at least five trace runs.
- [ ] Review the tool action-risk matrix.
- [ ] Run tests.
- [ ] Record a five-minute walkthrough showing diagnosis, handoff, approval, and metrics.
