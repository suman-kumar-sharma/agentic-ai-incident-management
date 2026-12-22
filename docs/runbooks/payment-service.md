# Payment service incident runbook (synthetic)

## Signals
- Gateway timeout and connection reset errors can indicate downstream dependency degradation.
- Elevated p95 latency combined with rising error rate suggests a dependency or saturation issue.
- A sudden change after a deployment is a hypothesis, not proof of causation.

## Investigation
1. Compare current metrics with the previous healthy baseline.
2. Check downstream gateway health and connection-pool saturation.
3. Inspect deployment timeline and error distribution.
4. Check retry queue depth and idempotency behavior.

## Remediation policy
Do not restart, roll back, replay payments or mutate data automatically. Prepare a change plan and require an authorized human reviewer. Confirm payment idempotency and reconciliation impact before any replay.

## Verification
Check error rate, p95 latency, queue depth and payment reconciliation after an approved change.
