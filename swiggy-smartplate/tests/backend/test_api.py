import csv
import io
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend" / "app"))

from fastapi.testclient import TestClient
from main import app


client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "Synthetic" in body["data_origin"]


def test_dashboard_matches_database():
    response = client.get("/api/dashboard")
    assert response.status_code == 200
    body = response.json()
    db_path = Path(__file__).resolve().parents[2] / "backend" / "smartplate.db"
    with sqlite3.connect(db_path) as conn:
        total = conn.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0]
        avg_rating = conn.execute("SELECT AVG(rating) FROM restaurants WHERE rating IS NOT NULL AND rating > 0").fetchone()[0]
        avg_cost = conn.execute("SELECT AVG(approx_cost_for_two) FROM restaurants").fetchone()[0]
    assert body["kpis"]["total"] == total
    assert abs(body["kpis"]["avg_rating"] - round(avg_rating, 2)) < 0.01
    assert abs(body["kpis"]["avg_cost"] - round(avg_cost)) < 1


def test_dashboard_filters_and_empty_state():
    response = client.get("/api/dashboard", params={"locality": "Indiranagar", "cuisine": "Biryani"})
    assert response.status_code == 200
    assert response.json()["kpis"]["total"] > 0

    empty = client.get("/api/dashboard", params={"locality": "No Such Locality"})
    assert empty.status_code == 200
    assert empty.json()["kpis"]["total"] == 0
    assert empty.json()["kpis"]["top_locality"] == "N/A"


def test_invalid_dashboard_parameters():
    assert client.get("/api/dashboard", params={"min_rating": -1}).status_code == 422
    assert client.get("/api/dashboard", params={"min_rating": 6}).status_code == 422
    assert client.get("/api/dashboard", params={"max_cost": -1}).status_code == 422


def test_restaurant_pagination_and_filters():
    response = client.get("/api/restaurants", params={"page": 1, "page_size": 5, "sort": "rating", "order": "desc"})
    assert response.status_code == 200
    body = response.json()
    assert body["page"] == 1
    assert body["page_size"] == 5
    assert len(body["items"]) == 5
    assert body["total"] >= 5

    invalid = client.get("/api/restaurants", params={"page": 0, "page_size": 101})
    assert invalid.status_code == 422


def test_restaurant_detail_not_found():
    assert client.get("/api/restaurants/999999").status_code == 404
    assert client.get("/api/restaurants/1").status_code == 200


def test_recommendation_calculation():
    payload = {"locality": "Indiranagar", "cuisine": "Biryani", "min_rating": 3.5, "max_budget": 800, "vegetarian": None}
    response = client.post("/api/recommendations", json=payload)
    assert response.status_code == 200
    body = response.json()
    assert body["items"]
    first = body["items"][0]
    rating_norm = max(0, min(1, (first["rating"] - 2) / 3))
    affordability = min(1, 800 / first["approx_cost_for_two"])
    locality_match = 1.0
    cuisine_match = 1.0
    expected = round(40 * rating_norm + 30 * affordability + 20 * cuisine_match + 10 * locality_match, 1)
    assert abs(first["recommendation_score"] - expected) < 0.11
    assert first["recommendation_score"] >= body["items"][-1]["recommendation_score"]


def test_recommendation_validation_and_empty():
    assert client.post("/api/recommendations", json={"min_rating": -1, "max_budget": 800}).status_code == 422
    assert client.post("/api/recommendations", json={"min_rating": 3, "max_budget": 99}).status_code == 422
    empty = client.post("/api/recommendations", json={"locality": "No Such Locality", "max_budget": 800})
    assert empty.status_code == 200
    assert empty.json()["items"] == []

def test_location_case_partial_typo_and_out_of_coverage():
    for location in ["indiranagar", "Indira", "Indranagar", "Indiranagar Bengaluru"]:
        response = client.post(
            "/api/recommendations",
            json={"locality": location, "max_budget": 800},
        )
        assert response.status_code == 200
        assert response.json()["items"]
        assert "Indiranagar" in response.json()["matched_localities"]

    city_search = client.post(
        "/api/recommendations",
        json={"locality": "Bengaluru", "max_budget": 800},
    )
    assert city_search.status_code == 200
    assert city_search.json()["items"]

    outside = client.post(
        "/api/recommendations",
        json={"locality": "Tiruppur", "max_budget": 800},
    )
    assert outside.status_code == 200
    assert outside.json()["items"] == []
    assert outside.json()["location_found"] is False
    assert "Bangalore" in outside.json()["message"]
    injection = client.get(
        "/api/dashboard",
        params={"locality": "Indiranagar' OR 1=1 --"},
    )
    assert injection.json()["kpis"]["total"] == 0

def test_metadata_lists_supported_localities():
    response = client.get("/api/metadata")
    assert response.status_code == 200
    assert "Indiranagar" in response.json()["localities"]
    assert response.json()["cuisines"]
    assert "Bangalore" in response.json()["coverage_note"]


def test_analysis_endpoints():
    for path in ["/api/value-analysis", "/api/locality-analysis", "/api/cuisine-analysis", "/api/business-opportunities"]:
        response = client.get(path)
        assert response.status_code == 200
        assert isinstance(response.json(), dict)


def test_compare_validation():
    assert client.post("/api/compare", json={"ids": [1]}).status_code == 422
    assert client.post("/api/compare", json={"ids": [1, 2]}).status_code == 200
    assert client.post("/api/compare", json={"ids": [999999, 999998]}).status_code == 404


def test_csv_export_is_valid_and_filtered():
    response = client.get("/api/export/csv", params={"locality": "Indiranagar"})
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    rows = list(csv.DictReader(io.StringIO(response.text)))
    assert rows
    assert all(row["locality"] == "Indiranagar" for row in rows)


def test_pdf_exports():
    for path in ["/api/export/pdf", "/api/export/opportunities/pdf"]:
        response = client.get(path)
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("application/pdf")
        assert response.content.startswith(b"%PDF")


