import json
from pathlib import Path
from datetime import datetime, timezone

TRACE_PATH = Path("traces/runs.jsonl")

def trace_event(event: dict):
    TRACE_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = {"timestamp": datetime.now(timezone.utc).isoformat(), **event}
    with TRACE_PATH.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(payload, ensure_ascii=False) + "\n")
