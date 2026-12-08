from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import Optional

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from database import get_connection, init_db
from analytics import cleaned_frame, filter_frame, value_score, resolve_localities

BASE = Path(__file__).resolve().parents[1]
CSV_PATH = BASE / "datasets" / "restaurant_market_proxy.csv"

app = FastAPI(title="SWIGGY SMARTPLATE API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:4173",
        "http://localhost:4173",
        "https://swiggy-smartplate.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def all_rows():
    conn = get_connection()
    rows = [dict(r) for r in conn.execute("SELECT * FROM restaurants").fetchall()]
    conn.close()
    return rows

def load_dataset():
    init_db()
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) AS c FROM restaurants").fetchone()["c"]
    if count == 0:
        df = pd.read_csv(CSV_PATH)
        df = df.drop_duplicates(subset=["name", "locality", "cuisines"], keep="first")
        df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
        df.loc[(df["rating"] < 0) | (df["rating"] > 5), "rating"] = pd.NA
        df.to_sql("restaurants", conn, if_exists="append", index=False)
        conn.commit()
    conn.close()

@app.on_event("startup")
def startup():
    load_dataset()

class RecommendationRequest(BaseModel):
    locality: Optional[str] = None
    cuisine: Optional[str] = None
    min_rating: float = Field(0, ge=0, le=5)
    max_budget: int = Field(5000, ge=100)
    vegetarian: Optional[str] = None

class CompareRequest(BaseModel):
    ids: list[int] = Field(min_length=2, max_length=5)

@app.get("/api/health")
def health():
    return {"status": "ok", "data_origin": "Synthetic demonstration sample", "dataset_label": "Restaurant market proxy dataset"}

@app.get("/api/metadata")
def metadata():
    df = cleaned_frame(all_rows())
    return {
        "localities": sorted(df["locality"].dropna().unique().tolist()),
        "cuisines": sorted({
            cuisine.strip()
            for value in df["cuisines"].dropna()
            for cuisine in value.split(",")
            if cuisine.strip()
        }),
        "coverage_note": "This demonstration dataset currently covers Bangalore localities only. Other places need source listings before recommendations can be made.",
        "dataset_label": "Restaurant market proxy dataset",
    }

@app.get("/api/dashboard")
def dashboard(
    locality: str = None,
    cuisine: str = None,
    min_rating: float = Query(None, ge=0, le=5),
    max_cost: int = Query(None, ge=0),
):
    df = cleaned_frame(all_rows())
    df = filter_frame(df, locality, cuisine, min_rating, max_cost)
    if df.empty:
        return {
            "kpis": {"total": 0, "avg_rating": 0, "avg_cost": 0, "cuisine_count": 0,
                     "top_locality": "N/A", "best_value": "N/A"},
            "localities": [], "cuisines": [], "rating_distribution": [], "price_categories": [],
            "scatter": [], "origin": "Synthetic demonstration sample",
        }
    valued = value_score(df)
    locality_counts = df.groupby("locality").size().sort_values(ascending=False)
    cuisine_counts = df["cuisines"].str.split(", ").explode().value_counts()
    rating_bins = pd.cut(df["rating"].dropna(), bins=[0, 2, 3, 3.5, 4, 4.5, 5], include_lowest=True)
    rating_counts = rating_bins.value_counts().sort_index()
    price_counts = valued["price_category"].value_counts()
    top_locality = locality_counts.index[0]
    best = valued.sort_values("value_score", ascending=False).iloc[0]
    return {
        "kpis": {
            "total": len(df),
            "avg_rating": round(float(df.loc[df["rating"] > 0, "rating"].mean()), 2),
            "avg_cost": round(float(df["approx_cost_for_two"].mean()), 0),
            "cuisine_count": int(cuisine_counts.shape[0]),
            "top_locality": top_locality,
            "best_value": best["name"],
        },
        "localities": [{"name": k, "count": int(v)} for k, v in locality_counts.head(10).items()],
        "cuisines": [{"name": k, "count": int(v)} for k, v in cuisine_counts.head(12).items()],
        "rating_distribution": [{"range": str(k), "count": int(v)} for k, v in rating_counts.items()],
        "price_categories": [{"name": k, "count": int(v)} for k, v in price_counts.items()],
        "scatter": valued[["name", "rating", "approx_cost_for_two", "value_score"]].dropna().head(100).to_dict("records"),
        "origin": "Synthetic demonstration sample",
    }

@app.get("/api/restaurants")
def restaurants(
    search: str = None, locality: str = None, cuisine: str = None,
    sort: str = "rating", order: str = "desc", page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=100),
):
    df = cleaned_frame(all_rows())
    df = filter_frame(df, locality, cuisine)
    if search:
        df = df[df["name"].str.contains(search, case=False, na=False)]
    sort = sort if sort in {"name", "rating", "approx_cost_for_two", "locality"} else "rating"
    df = df.sort_values(sort, ascending=(order == "asc"), na_position="last")
    total = len(df)
    start = (page - 1) * page_size
    items = value_score(df.iloc[start:start + page_size]).to_dict("records")
    return {"items": items, "total": total, "page": page, "page_size": page_size, "pages": max(1, (total + page_size - 1) // page_size)}

@app.get("/api/restaurants/{restaurant_id}")
def restaurant_detail(restaurant_id: int):
    for row in all_rows():
        if int(row["id"]) == restaurant_id:
            df = cleaned_frame([row])
            return value_score(df).to_dict("records")[0]
    raise HTTPException(status_code=404, detail="Restaurant not found")

@app.post("/api/recommendations")
def recommendations(req: RecommendationRequest):
    df = cleaned_frame(all_rows())
    available_localities = sorted(df["locality"].dropna().unique().tolist())
    matched_localities = resolve_localities(available_localities, req.locality) if req.locality else []
    if req.locality and not matched_localities:
        return {
            "items": [],
            "calculation": "Weighted score: 40% rating, 30% affordability, 20% cuisine match, 10% locality match",
            "location_found": False,
            "message": f"No listings for '{req.locality}' in the current restaurant-market proxy dataset. This demo currently covers Bangalore localities only.",
            "available_localities": available_localities,
        }
    df = filter_frame(df, req.locality, req.cuisine, req.min_rating, req.max_budget)
    df = df[df["rating"] > 0]
    if req.vegetarian:
        df = df[df["vegetarian"].str.lower() == req.vegetarian.lower()]
    if df.empty:
        return {"items": [], "calculation": "Weighted score: 40% rating, 30% affordability, 20% cuisine match, 10% locality match"}

    df = value_score(df)
    median_cost = df["approx_cost_for_two"].median()
    locality_match = df["locality"].isin(matched_localities).astype(float) if req.locality else 1.0
    cuisine_match = df["cuisines"].str.lower().str.contains((req.cuisine or "").lower(), na=False).astype(float) if req.cuisine else 1.0
    rating_norm = ((df["rating"].fillna(0) - 2) / 3).clip(0, 1)
    affordability = (req.max_budget / df["approx_cost_for_two"].clip(lower=1)).clip(0, 1)
    score = (
        40 * rating_norm +
        30 * affordability +
        20 * cuisine_match +
        10 * locality_match
    )
    df["recommendation_score"] = score.round(1)
    df["recommendation_explanation"] = (
        "Rating " + df["rating"].fillna(0).astype(str) +
        "/5; cost ₹" + df["approx_cost_for_two"].astype(str) +
        " vs budget ₹" + str(req.max_budget) +
        "; " + df["cuisines"]
    )
    df = df.sort_values(["recommendation_score", "rating"], ascending=[False, False])
    return {
        "items": df.head(20).to_dict("records"),
        "calculation": "Transparent weighted score = 40% normalized rating + 30% budget affordability + 20% cuisine match + 10% locality match.",
        "location_found": bool(matched_localities) if req.locality else None,
        "matched_localities": matched_localities,
    }

@app.get("/api/value-analysis")
def value_analysis():
    df = value_score(cleaned_frame(all_rows()))
    ranked = df.sort_values("value_score", ascending=False).head(15)
    affordable = df[(df["rating"] >= 4) & (df["approx_cost_for_two"] <= df["approx_cost_for_two"].median())].sort_values("value_score", ascending=False).head(15)
    expensive = df[(df["approx_cost_for_two"] >= df["approx_cost_for_two"].quantile(.75)) & (df["rating"] < 3.5)].sort_values("value_score").head(15)
    price = df.groupby("price_category", dropna=False).agg(avg_rating=("rating","mean"), avg_cost=("approx_cost_for_two","mean"), count=("id","count")).reset_index()
    return {
        "ranked": ranked[["id","name","locality","rating","approx_cost_for_two","value_score"]].to_dict("records"),
        "affordable": affordable[["id","name","locality","rating","approx_cost_for_two","value_score"]].to_dict("records"),
        "expensive": expensive[["id","name","locality","rating","approx_cost_for_two","value_score"]].to_dict("records"),
        "price_comparison": [{"name": r["price_category"], "avg_rating": round(float(r["avg_rating"] or 0),2), "avg_cost": round(float(r["avg_cost"] or 0)), "count": int(r["count"])} for r in price.to_dict("records")],
        "scatter": df[["name","rating","approx_cost_for_two","value_score"]].dropna().head(250).to_dict("records"),
    }

@app.get("/api/locality-analysis")
def locality_analysis():
    df = cleaned_frame(all_rows())
    median_cost = df["approx_cost_for_two"].median()
    rows = []
    for locality, g in df.groupby("locality"):
        affordable = int(((g["approx_cost_for_two"] <= median_cost)).sum())
        rows.append({
            "locality": locality, "restaurant_count": len(g),
            "avg_rating": round(float(g.loc[g["rating"] > 0, "rating"].mean()), 2) if (g["rating"] > 0).any() else 0,
            "avg_cost": round(float(g["approx_cost_for_two"].mean()), 0),
            "affordable_count": affordable,
        })
    return {"items": sorted(rows, key=lambda x: x["restaurant_count"], reverse=True),
            "median_cost": round(float(median_cost))}

@app.get("/api/cuisine-analysis")
def cuisine_analysis():
    df = cleaned_frame(all_rows())
    df["rating"] = df["rating"].replace(0, pd.NA)
    expanded = df.assign(cuisine=df["cuisines"].str.split(", ")).explode("cuisine")
    cuisine = expanded.groupby("cuisine").agg(count=("id","count"), avg_rating=("rating","mean"), avg_cost=("approx_cost_for_two","mean")).reset_index()
    top = cuisine.sort_values("count", ascending=False)
    locality_map = expanded.groupby(["locality","cuisine"]).size().reset_index(name="count")
    return {
        "items": [{"name": r["cuisine"], "count": int(r["count"]), "avg_rating": round(float(r["avg_rating"] or 0),2), "avg_cost": round(float(r["avg_cost"] or 0))} for r in cuisine.to_dict("records")],
        "common": [{"name": r["cuisine"], "count": int(r["count"])} for r in top.head(10).to_dict("records")],
        "least": [{"name": r["cuisine"], "count": int(r["count"])} for r in top.tail(10).sort_values("count").to_dict("records")],
        "by_locality": locality_map.to_dict("records"),
        "caveat": "Low representation indicates listing supply in this proxy dataset, not proven consumer demand.",
    }

@app.get("/api/business-opportunities")
def business_opportunities():
    df = cleaned_frame(all_rows())
    median_cost = df["approx_cost_for_two"].median()
    opportunities = []
    for locality, g in df.groupby("locality"):
        count = len(g)
        affordable = int((g["approx_cost_for_two"] <= median_cost).sum())
        valid_ratings = g.loc[g["rating"] > 0, "rating"]
        avg_rating = float(valid_ratings.mean()) if len(valid_ratings) else 0.0
        count_factor = max(0, (df.groupby("locality").size().median() - count) / max(1, df.groupby("locality").size().median()))
        affordable_factor = max(0, (median_cost / 500 - affordable / max(1,count)))
        rating_factor = max(0, (avg_rating - df["rating"].mean()) / 1.5)
        score = round(min(100, 45 * count_factor + 35 * affordable_factor + 20 * rating_factor), 1)
        opportunities.append({
            "locality": locality, "restaurant_count": count, "affordable_count": affordable,
            "avg_rating": round(avg_rating,2), "opportunity_score": score,
            "explanation": f"{count} listings; {affordable} below the dataset median cost; average rating {avg_rating:.2f}. Score prioritizes limited choice, affordability gaps, and strong ratings.",
        })
    return {"items": sorted(opportunities, key=lambda x: x["opportunity_score"], reverse=True),
            "method": "Opportunity score is 45% relative listing scarcity, 35% affordable-choice gap, and 20% rating strength. It is evidence-based, not a demand forecast."}

@app.post("/api/compare")
def compare(req: CompareRequest):
    ids = set(req.ids)
    df = cleaned_frame([r for r in all_rows() if int(r["id"]) in ids])
    if df.empty:
        raise HTTPException(status_code=404, detail="No restaurants found")
    return {"items": value_score(df).to_dict("records")}

@app.get("/api/export/csv")
def export_csv(
    locality: str = None,
    cuisine: str = None,
    min_rating: float = Query(None, ge=0, le=5),
    max_cost: int = Query(None, ge=0),
):
    df = filter_frame(cleaned_frame(all_rows()), locality, cuisine, min_rating, max_cost)
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=smartplate_restaurants.csv"})

@app.get("/api/export/opportunities/pdf")
def export_opportunities_pdf():
    data = business_opportunities()["items"]
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    c.setTitle("SWIGGY SMARTPLATE Business Opportunity Report")
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 60, "SWIGGY SMARTPLATE")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, height - 85, "Business Opportunity Report - Restaurant Market Proxy")
    c.setFont("Helvetica", 9)
    y = height - 115
    c.drawString(50, y, "Scores indicate listing and affordability signals, not consumer demand.")
    y -= 30
    for item in data:
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, f"{item['locality']} - Opportunity score {item['opportunity_score']}")
        y -= 16
        c.setFont("Helvetica", 9)
        c.drawString(50, y, item["explanation"])
        y -= 24
        if y < 60:
            c.showPage()
            y = height - 50
    c.save()
    buf.seek(0)
    return StreamingResponse(
        buf,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=smartplate_business_opportunities.pdf"},
    )

@app.get("/api/export/pdf")
def export_pdf():
    df = cleaned_frame(all_rows())
    valued = value_score(df).sort_values("value_score", ascending=False)
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4
    c.setTitle("SWIGGY SMARTPLATE Analysis Report")
    c.drawString(50, height - 60, "SWIGGY SMARTPLATE")
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, height - 85, "Restaurant Market Proxy Dataset - Synthetic Demonstration Sample")
    c.setFont("Helvetica", 10)
    y = height - 115
    c.drawString(50, y, f"Analyzed listings: {len(df)} | Average rating: {df['rating'].mean():.2f}")
    y -= 20
    c.drawString(50, y, f"Average approximate cost for two: INR {df['approx_cost_for_two'].mean():.0f}")
    y -= 35
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Top value-for-money listings")
    c.setFont("Helvetica", 9)
    y -= 20
    for _, r in valued.head(15).iterrows():
        c.drawString(50, y, f"{r['name']} | {r['locality']} | Rating {r['rating']} | Cost INR {r['approx_cost_for_two']} | Score {r['value_score']}")
        y -= 16
        if y < 50:
            c.showPage()
            y = height - 50
    c.save()
    buf.seek(0)
    return StreamingResponse(buf, media_type="application/pdf",
                             headers={"Content-Disposition": "attachment; filename=smartplate_analysis_report.pdf"})
