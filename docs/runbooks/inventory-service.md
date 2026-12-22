# Inventory service incident runbook (synthetic)

## Signals
- Queue lag may indicate consumer slowdown or database contention.
- Reservation conflicts require checking idempotency and transaction boundaries.
- CPU saturation alone is not enough to identify root cause.

## Investigation
1. Inspect queue lag and consumer throughput.
2. Check database connection health and lock contention.
3. Compare deployment changes and dependency health.
4. Verify reservation consistency before replaying messages.

## Remediation policy
Do not replay messages or mutate stock records automatically. Require human approval and verify idempotency before a replay.

## Verification
Confirm queue lag is declining and inventory reservation invariants remain valid.
