# Failure modes and safe behavior

| Failure mode | Detection | Expected behavior | Evidence |
|---|---|---|---|
| Malformed log payload | Log tool receives a non-list or non-string entry | Raise a typed validation error; API returns 422 | `tests/test_tools.py` |
| Invalid metric payload | Metric tool receives a non-object or non-numeric value | Reject the input; do not make a diagnosis from invalid data | `app/tools.py` |
| Missing/unknown runbook | Service does not match a known local runbook | Return the generic runbook and make the evidence limitation visible | `app/tools.py` |
| Unexpected workflow exception | Agent graph raises an unhandled exception | Return a safe 500 message and record an error trace without leaking internal details | `app/main.py` |
| High-risk recommendation | Severity is high/critical | Hold the proposed action until a human approves or rejects it | `app/main.py` |

## Demonstration note

The current tools are local deterministic functions, so network timeout and external API outage simulation are not yet part of the MVP. A production-oriented extension should add a mock API adapter with configurable latency, timeout, retry budget and circuit-breaker tests.
