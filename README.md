# Agentic AI Incident Management

A local-first multi-agent capstone for investigating synthetic production incidents. It demonstrates an orchestrator-worker workflow, explicit tools, short- and long-term memory, RAG-style runbook retrieval, human approval for high-risk remediation, failure handling, evaluation, and traces.

## Quick start

Requirements: Python 3.11+.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

The initial implementation is deterministic and runs locally without an LLM API key. This makes the demo reproducible and safe. LLM integration is an optional extension; no production systems are contacted and remediation is simulated only.

## Try it

```bash
python scripts/demo.py
python -m evaluation.run_eval
pytest
```

## API

- `POST /incidents/analyze`: orchestrate diagnosis and recommendation.
- `POST /approvals/{incident_id}`: approve/reject a high-risk mock action.
- `GET /memory/{incident_id}`: retrieve episodic memory.
- `GET /health`: health check.

## Architecture

1. Orchestrator creates a plan and coordinates specialist agents.
2. Diagnostic Agent invokes log-search and metrics-inspection tools.
3. Resolution Agent retrieves a runbook and recommends a response.
4. High/critical incidents pause for human approval.
5. SQLite stores incident memory and audit events.
6. JSONL traces capture workflow events.
7. A 10-task harness reports success, latency, and estimated cost.

See [architecture](docs/architecture.md), [governance](docs/governance.md), and [evaluation](evaluation/README.md).

## Safety boundary

All inputs are synthetic. The demo never executes real restarts, rollbacks, or infrastructure changes. Do not add company logs, customer data, credentials, or internal runbooks.

## Evidence checklist

- [ ] Run the 10-task evaluation and retain the generated report.
- [ ] Capture at least five trace runs.
- [ ] Review the tool action-risk matrix.
- [ ] Run tests.
- [ ] Record a five-minute walkthrough showing diagnosis, handoff, approval, and metrics.
