# Five-minute demonstration script

1. **0:00–0:40 — Problem:** explain that incident triage is noisy and time-consuming; all data here is synthetic.
2. **0:40–1:20 — Architecture:** show the LangGraph planner -> Diagnostic Agent -> Resolution Agent state graph.
3. **1:20–2:40 — Happy path:** submit the sample payment incident and explain log/metric tool outputs and runbook retrieval.
4. **2:40–3:30 — Safety:** show the pending approval for the proposed high-risk rollback and reject or approve the mock action.
5. **3:30–4:20 — Memory and traces:** open the incident memory endpoint and show `traces/runs.jsonl`.
6. **4:20–5:00 — Evaluation:** run `python -m evaluation.run_eval`; explain success rate, latency and local zero-model-cost baseline.

Never claim the mock action changed a real service. Explain that production integration requires a security review, least privilege, tenant isolation, data controls and an operational rollback plan.
