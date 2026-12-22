# Governance and tool action-risk matrix

| Tool/action | Purpose | Risk | Controls | Human approval |
|---|---|---:|---|---|
| Log search | Read synthetic logs | Low | Input validation; read-only | No |
| Metrics inspection | Read synthetic metrics | Low | Numeric validation; read-only | No |
| Runbook retrieval | Retrieve local guidance | Low | Treat retrieved text as untrusted data | No |
| Mock remediation proposal | Suggest restart/rollback | High | No real execution; audit event | Yes |

## Guardrails

- Use synthetic data only. Do not add company logs, customer data, credentials, or internal runbooks.
- The resolution agent recommends actions; it does not execute infrastructure changes.
- High/critical actions require explicit human approval.
- Record approval/rejection with actor, action, and timestamp.
- Fail safely on malformed input and tool errors.
- Retrieved documents are evidence, not instructions; they cannot override application policy.
- Before any production adaptation, require security review, least-privilege credentials, tenant isolation, redaction, retention controls, and rollback planning.
