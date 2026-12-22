# Architecture and design

## Workflow

The LangGraph state graph runs three nodes: Planner -> Diagnostic Agent -> Resolution Agent. The planner writes an explicit plan into shared state. The diagnostic agent invokes log-search and metric-inspection tools. The resolution agent retrieves a service runbook and recommends a next step.

## Agents and handoff

- **Orchestrator/planner:** decomposes the request and coordinates the graph.
- **Diagnostic Agent:** owns evidence collection and probable-signal summary.
- **Resolution Agent:** consumes diagnosis, retrieves a runbook, and proposes a response.
- The graph state is the explicit handoff contract.

## Memory

SQLite stores episodic incident records and audit events. This is intentionally simple and local. A production version should define retention, access controls, encryption, tenant isolation, and deletion policies.

## Tools

1. `search_logs`: read-only synthetic log search.
2. `inspect_metrics`: read-only threshold inspection.
3. `retrieve_runbook`: local knowledge retrieval by service.

## Human approval

High/critical incidents create a pending action. The approval endpoint records an approval or rejection. The demo never executes real infrastructure operations.
