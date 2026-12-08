from pathlib import Path
import sqlite3
import os
import tempfile

if os.getenv("VERCEL"):
    DB_PATH = Path(tempfile.gettempdir()) / "smartplate.db"
else:
    DB_PATH = Path(__file__).resolve().parents[1] / "smartplate.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS restaurants (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            rating REAL,
            votes INTEGER,
            locality TEXT,
            cuisines TEXT,
            approx_cost_for_two INTEGER,
            online_order TEXT,
            table_booking TEXT,
            vegetarian TEXT,
            rest_type TEXT,
            data_origin TEXT
        )
    """)
    conn.commit()
    conn.close()
