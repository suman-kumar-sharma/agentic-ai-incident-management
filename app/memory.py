"""SQLite episodic memory and append-only audit events for the local demo."""
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path("data/incident_memory.db")

def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS incidents (
        incident_id TEXT PRIMARY KEY, service TEXT, summary TEXT,
        diagnosis TEXT, recommendation TEXT, created_at TEXT
    )""")
    con.execute("""CREATE TABLE IF NOT EXISTS audit (
        id INTEGER PRIMARY KEY AUTOINCREMENT, incident_id TEXT,
        action TEXT, actor TEXT, detail TEXT, created_at TEXT
    )""")
    return con

def save_incident(incident_id, service, summary, diagnosis, recommendation):
    with _connect() as con:
        con.execute("INSERT OR REPLACE INTO incidents VALUES (?, ?, ?, ?, ?, ?)",
            (incident_id, service, summary, diagnosis, recommendation, datetime.now(timezone.utc).isoformat()))

def get_incident(incident_id):
    with _connect() as con:
        row = con.execute("SELECT * FROM incidents WHERE incident_id=?", (incident_id,)).fetchone()
    if not row:
        return None
    return dict(zip(("incident_id", "service", "summary", "diagnosis", "recommendation", "created_at"), row))

def audit(incident_id, action, actor, detail):
    with _connect() as con:
        con.execute("INSERT INTO audit (incident_id, action, actor, detail, created_at) VALUES (?, ?, ?, ?, ?)",
            (incident_id, action, actor, detail, datetime.now(timezone.utc).isoformat()))
