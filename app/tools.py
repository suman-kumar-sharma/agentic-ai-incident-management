"""Explicit, deterministic tools used by the agents. All data is synthetic."""
RUNBOOKS = {
    "payment": "Payment runbook: inspect gateway latency, dependency health, connection-pool saturation and recent deployments. Prepare rollback only after human approval.",
    "inventory": "Inventory runbook: inspect database connectivity, queue lag and reservation conflicts. Reprocess only with idempotency protection.",
    "generic": "Generic runbook: correlate logs and metrics, inspect recent deployments and dependencies, then validate recovery."
}

def search_logs(logs: list[str]) -> dict:
    if not isinstance(logs, list):
        raise TypeError("logs must be a list")
    if any(not isinstance(item, str) for item in logs):
        raise TypeError("each log entry must be a string")
    errors = [item for item in logs if any(word in item.lower() for word in ("error", "exception", "timeout", "failed"))]
    return {"total": len(logs), "errors": errors}

def inspect_metrics(metrics: dict[str, float]) -> dict:
    if not isinstance(metrics, dict):
        raise TypeError("metrics must be an object")
    alerts = []
    for name, value in metrics.items():
        if not isinstance(value, (int, float)):
            raise TypeError(f"metric {name} must be numeric")
        key = name.lower()
        if ("error_rate" in key and value > 0.05) or ("latency" in key and value > 1000) or ("cpu" in key and value > 85) or ("queue_lag" in key and value > 100):
            alerts.append(f"{name} elevated: {value}")
    return {"values": metrics, "alerts": alerts}

def retrieve_runbook(service: str) -> dict:
    name = service.lower()
    key = "payment" if "payment" in name else "inventory" if "inventory" in name else "generic"
    return {"source": f"{key}-runbook.md", "content": RUNBOOKS[key]}
