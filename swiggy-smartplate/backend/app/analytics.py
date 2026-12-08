import pandas as pd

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
        result = result[result["locality"].str.lower() == locality.lower()]
    if cuisine:
        result = result[result["cuisines"].str.lower().str.contains(cuisine.lower(), na=False)]
    if min_rating is not None:
        result = result[result["rating"].fillna(0) >= min_rating]
    if max_cost is not None:
        result = result[result["approx_cost_for_two"].fillna(999999) <= max_cost]
    return result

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
