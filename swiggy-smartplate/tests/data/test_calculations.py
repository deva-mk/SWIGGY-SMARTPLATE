import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "backend" / "datasets" / "restaurant_market_proxy.csv"


def test_proxy_dataset_calculations():
    with DATA.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) > 500
    ratings = [float(r["rating"]) for r in rows if r["rating"] and float(r["rating"]) > 0]
    costs = [int(r["approx_cost_for_two"]) for r in rows]
    assert len(set(r["id"] for r in rows)) == len(rows)
    assert all(0 <= r <= 5 for r in ratings)
    assert all(c > 0 for c in costs)
    average = sum(ratings) / len(ratings)
    assert 2.0 <= average <= 5.0


def test_recommendation_formula_independent():
    rating = 4.2
    budget = 800
    cost = 665
    rating_norm = max(0, min(1, (rating - 2) / 3))
    affordability = min(1, budget / cost)
    score = round(40 * rating_norm + 30 * affordability + 20 * 1 + 10 * 1, 1)
    assert math.isclose(score, 89.3, abs_tol=0.11)
