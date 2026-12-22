import json
import time
from pathlib import Path
from .tasks import load_tasks
from app.agents import orchestrate

def main():
    results = []
    for task in load_tasks():
        start = time.perf_counter()
        state = orchestrate(task)
        latency = round((time.perf_counter() - start) * 1000, 3)
        success = bool(state.get("diagnosis", {}).get("summary") and state.get("resolution", {}).get("recommendation"))
        results.append({"task_id": task["id"], "success": success, "latency_ms": latency, "estimated_cost_usd": 0.0})
    successful = sum(item["success"] for item in results)
    report = {"total": len(results), "successful": successful, "success_rate": successful / len(results),
              "average_latency_ms": round(sum(x["latency_ms"] for x in results) / len(results), 3),
              "estimated_cost_usd": 0.0,
              "cost_note": "Deterministic local baseline; no external LLM calls are made.", "tasks": results}
    Path("evaluation/results.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
