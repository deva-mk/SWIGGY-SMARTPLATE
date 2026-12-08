import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "backend" / "smartplate.db"


def test_database_integrity():
    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row
        count = conn.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0]
        duplicate_count = conn.execute(
            "SELECT COUNT(*) FROM (SELECT name, locality, cuisines, COUNT(*) c FROM restaurants GROUP BY name, locality, cuisines HAVING c > 1)"
        ).fetchone()[0]
        invalid_ratings = conn.execute(
            "SELECT COUNT(*) FROM restaurants WHERE rating IS NOT NULL AND (rating <= 0 OR rating > 5)"
        ).fetchone()[0]
        invalid_costs = conn.execute(
            "SELECT COUNT(*) FROM restaurants WHERE approx_cost_for_two IS NOT NULL AND approx_cost_for_two <= 0"
        ).fetchone()[0]
    assert count > 0
    assert duplicate_count == 0
    assert invalid_ratings == 0
    assert invalid_costs == 0
