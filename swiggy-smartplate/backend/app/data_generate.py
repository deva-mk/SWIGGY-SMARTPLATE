import csv
import random
from pathlib import Path

random.seed(42)
base = Path(__file__).resolve().parents[1]
output = base / "datasets" / "restaurant_market_proxy.csv"

localities = [
    ("Indiranagar", 1.08), ("Koramangala", 1.12), ("Whitefield", 0.92),
    ("HSR Layout", 0.98), ("Jayanagar", 0.88), ("Marathahalli", 0.82),
    ("BTM Layout", 0.78), ("Electronic City", 0.76), ("Malleshwaram", 1.02),
    ("Bannerghatta Road", 0.84),
]
cuisines = [
    "North Indian", "South Indian", "Chinese", "Biryani", "Fast Food",
    "Cafe", "Bengali", "Continental", "Mexican", "Desserts",
    "Healthy", "Andhra", "Kerala", "Italian",
]
prefixes = ["Urban", "The Royal", "Green Leaf", "Spice", "Fresh", "Cloud", "Savour",
            "Bangalore", "Flavour", "Biryani", "Daily", "Corner", "House of"]
suffixes = ["Kitchen", "Bowl", "Cafe", "Diner", "Grill", "Table", "Eats", "Corner",
            "Express", "Garden", "Crust", "Platter"]

rows = []
for i in range(1, 601):
    locality, location_factor = random.choice(localities)
    primary = random.choice(cuisines)
    selected = [primary]
    if random.random() < 0.55:
        selected.append(random.choice([c for c in cuisines if c != primary]))
    cuisine_text = ", ".join(selected)
    cost = int(round(random.gauss(520, 220) * location_factor))
    cost = max(150, min(cost, 1800))
    rating = round(max(2.2, min(5.0, random.gauss(3.85, 0.48))), 1)
    votes = random.randint(20, 2200)
    if random.random() < 0.12:
        rating = ""
    vegetarian = "Yes" if primary in {"South Indian", "Andhra", "Kerala", "Cafe", "Healthy", "Desserts"} or random.random() < 0.18 else "No"
    name = f"{random.choice(prefixes)} {random.choice(suffixes)}"
    row = {
        "id": i,
        "name": name,
        "rating": rating,
        "votes": votes,
        "locality": locality,
        "cuisines": cuisine_text,
        "approx_cost_for_two": cost,
        "online_order": "Yes" if random.random() < 0.82 else "No",
        "table_booking": "Yes" if random.random() < 0.28 else "No",
        "vegetarian": vegetarian,
        "rest_type": random.choice(["Quick Bites", "Casual Dining", "Cafe", "Cloud Kitchen", "Delivery"]),
        "data_origin": "Synthetic demonstration sample",
    }
    identity = (row["name"], row["locality"], row["cuisines"])
    existing = {(r["name"], r["locality"], r["cuisines"]) for r in rows}
    if identity not in existing:
        rows.append(row)

output.parent.mkdir(parents=True, exist_ok=True)
with output.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
print(output)
