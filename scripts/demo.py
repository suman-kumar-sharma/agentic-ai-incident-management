import json
import urllib.request

payload = {
    "incident_id": "INC-DEMO-001", "service": "payment-service",
    "summary": "Elevated payment failures after a deployment", "severity": "high",
    "logs": ["ERROR payment gateway timeout", "WARN retry queue growing"],
    "metrics": {"error_rate": 0.18, "p95_latency_ms": 1800, "cpu": 72}
}
request = urllib.request.Request("http://127.0.0.1:8000/incidents/analyze",
    data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
with urllib.request.urlopen(request, timeout=10) as response:
    result = json.loads(response.read())
print(json.dumps(result, indent=2))
