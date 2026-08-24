import sqlite3
from contextlib import contextmanager

DB_PATH = "jeevansetu.db"

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS survivors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lat REAL, lng REAL,
            severity REAL, risk REAL, isolation REAL, waiting_time REAL, distance REAL,
            priority_score REAL, priority_level TEXT,
            status TEXT DEFAULT 'waiting',
            detected_at TEXT DEFAULT (datetime('now'))
        );
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT, type TEXT,
            lat REAL, lng REAL,
            battery REAL DEFAULT 100, speed REAL DEFAULT 0.0008,
            status TEXT DEFAULT 'idle',
            assigned_survivor_id INTEGER
        );
        CREATE TABLE IF NOT EXISTS missions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            survivor_id INTEGER, asset_id INTEGER,
            status TEXT DEFAULT 'active',
            start_time TEXT DEFAULT (datetime('now')),
            end_time TEXT,
            response_time REAL, distance REAL, outcome TEXT
        );
        CREATE TABLE IF NOT EXISTS sos_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lat REAL, lng REAL, message TEXT,
            resolved INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now'))
        );
        """)

def seed_assets():
    with get_db() as db:
        count = db.execute("SELECT COUNT(*) c FROM assets").fetchone()["c"]
        if count == 0:
            assets = [
                ("Drone-1", "drone", 28.6139, 77.2090),
                ("Drone-2", "drone", 28.6200, 77.2150),
                ("Rover-1", "rover", 28.6100, 77.2050),
                ("Rover-2", "rover", 28.6250, 77.2200),
            ]
            db.executemany(
                "INSERT INTO assets (name,type,lat,lng) VALUES (?,?,?,?)", assets
            )
