import sqlite3
from pathlib import Path
from datetime import datetime, timezone
import json
import threading

def utc_now():
    return datetime.now(timezone.utc).isoformat()

class ObservationStore:
    def __init__(self, path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                mode TEXT NOT NULL,
                label TEXT,
                image_path TEXT,
                metrics_json TEXT NOT NULL
            )
        """)
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS input_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                event_value TEXT,
                x INTEGER,
                y INTEGER,
                window_title TEXT
            )
        """)
        self.db.commit()

    def add_observation(self, session_id, mode, label, image_path, metrics):
        with self.lock:
            self.db.execute(
                """INSERT INTO observations
                (session_id, timestamp, mode, label, image_path, metrics_json)
                VALUES (?, ?, ?, ?, ?, ?)""",
                (session_id, utc_now(), mode, label,
                 str(image_path) if image_path else None, json.dumps(metrics))
            )
            self.db.commit()

    def add_input(self, session_id, event_type, event_value, x, y, window_title):
        with self.lock:
            self.db.execute(
                """INSERT INTO input_events
                (session_id, timestamp, event_type, event_value, x, y, window_title)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (session_id, utc_now(), event_type, str(event_value) if event_value is not None else None,
                 x, y, window_title)
            )
            self.db.commit()

    def close(self):
        with self.lock:
            self.db.close()
