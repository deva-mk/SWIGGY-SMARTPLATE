import pandas as pd
import re
from difflib import SequenceMatcher

def cleaned_frame(rows):
    df = pd.DataFrame([dict(r) for r in rows])
    if df.empty:
        return df
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["approx_cost_for_two"] = pd.to_numeric(df["approx_cost_for_two"], errors="coerce")
    df["votes"] = pd.to_numeric(df["votes"], errors="coerce").fillna(0)
    df["name"] = df["name"].fillna("Unknown").astype(str).str.strip()
    df["locality"] = df["locality"].fillna("Unknown").astype(str).str.strip()
    df["cuisines"] = df["cuisines"].fillna("Other").astype(str).str.strip()
    df = df[(df["rating"].isna()) | ((df["rating"] >= 0) & (df["rating"] <= 5))]
    df = df[df["approx_cost_for_two"].isna() | (df["approx_cost_for_two"] > 0)]
    df = df.drop_duplicates(subset=["name", "locality", "cuisines"])
    df["rating"] = df["rating"].replace(0, pd.NA).fillna(0)
    return df

def filter_frame(df, locality=None, cuisine=None, min_rating=None, max_cost=None):
    result = df.copy()
    if locality:
        matches = resolve_localities(result["locality"].dropna().unique(), locality)
        result = result[result["locality"].isin(matches)]
    if cuisine:
        result = result[result["cuisines"].str.lower().str.contains(cuisine.lower(), na=False, regex=False)]
    if min_rating is not None:
        result = result[result["rating"].fillna(0) >= min_rating]
    if max_cost is not None:
        result = result[result["approx_cost_for_two"].fillna(999999) <= max_cost]
    return result

def _normalize_place(value):
    return re.sub(r"[^a-z0-9]+", "", str(value).casefold())

def resolve_localities(localities, query):
    query_key = _normalize_place(query)
    if not query_key:
        return []

    choices = list(localities)
    query_words = set(re.findall(r"[a-z0-9]+", str(query).casefold()))
    city_aliases = {"bengaluru", "bangalore", "blr", "india"}
    if query_words and query_words <= city_aliases:
        return choices
    if query_words & {"or", "and", "select", "union", "where", "drop", "delete", "insert", "update"}:
        return []

    normalized = {place: _normalize_place(place) for place in choices}
    exact = [place for place, key in normalized.items() if key == query_key]
    if exact:
        return exact

    partial = [
        place for place, key in normalized.items()
        if len(query_key) >= 3 and query_key in key
    ]
    if partial:
        return partial

    token_matches = [
        place for place in choices
        if (
            (place_words := set(re.findall(r"[a-z0-9]+", str(place).casefold())))
            and place_words.issubset(query_words)
            and query_words - place_words <= {"bengaluru", "bangalore", "blr", "india", "city"}
        )
    ]
    if token_matches:
        return token_matches

    if len(query_key) < 5:
        return []
    scored = sorted(
        ((SequenceMatcher(None, query_key, key).ratio(), place) for place, key in normalized.items()),
        reverse=True,
    )
    return [scored[0][1]] if scored and scored[0][0] >= 0.82 else []

def value_score(df):
    work = df.copy()
    median_rating = work.loc[work["rating"] > 0, "rating"].median() if (work["rating"] > 0).any() else 0
    valid_rating = work["rating"].replace(0, pd.NA).fillna(median_rating)
    rating_norm = ((valid_rating - 2) / 3).clip(0, 1)
    costs = work["approx_cost_for_two"].fillna(work["approx_cost_for_two"].median())
    median = costs.median()
    affordability = (median / costs).clip(0, 1)
    work["value_score"] = ((0.55 * rating_norm + 0.45 * affordability) * 100).round(1)
    work["price_category"] = pd.cut(
        costs, bins=[-1, 300, 700, 1800, 10**9],
        labels=["Budget", "Moderate", "Premium", "Luxury"],
    ).astype(str)
    return work
