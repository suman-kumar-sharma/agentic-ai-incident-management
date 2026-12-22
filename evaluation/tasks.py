import json
from pathlib import Path

def load_tasks():
    return json.loads(Path("evaluation/tasks.json").read_text(encoding="utf-8"))
