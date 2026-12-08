# SWIGGY SMARTPLATE

## Live deployment

Production: https://swiggy-smartplate.vercel.app

SWIGGY SMARTPLATE is a complete FastAPI + React analytics and recommendation prototype for evaluating restaurant-listing markets.

## Important data notice

The original provided project contains Zomato-oriented cleaning logic and report assets but does not include the raw restaurant CSV. To keep the prototype functional, it uses a **clearly labeled synthetic restaurant-market demonstration dataset** (`backend/datasets/restaurant_market_proxy.csv`). It is not actual Swiggy or Zomato data and must not be presented as operational performance. When a real Swiggy dataset is available, replace or ingest it through the SQLite loading flow.

## Windows PowerShell setup

```powershell
cd C:\Users\admin\Downloads\Zomato-Restaurant-Analytics-main\swiggy-smartplate

cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
cd app
py data_generate.py
py -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Open a second PowerShell:

```powershell
cd C:\Users\admin\Downloads\Zomato-Restaurant-Analytics-main\swiggy-smartplate\frontend
npm install
npm run dev -- --host 127.0.0.1
```

Open `http://localhost:5173`. API docs are at `http://127.0.0.1:8000/docs`.

## Recommendation calculation

The finder uses:

- 40% normalized restaurant rating: `((rating - 2) / 3)`, bounded between 0 and 1
- 30% budget affordability: `minimum(1, selected budget / restaurant cost)`
- 20% cuisine match: 1 when the selected cuisine appears in the cuisine list, otherwise 0
- 10% locality match: 1 for the selected locality, otherwise 0

Value-for-money uses 55% normalized rating and 45% affordability relative to the dataset median cost:
`(median_cost / restaurant_cost)`, bounded between 0 and 1.

## Data model

`backend/app/database.py` creates a local SQLite database and loads `backend/datasets/restaurant_market_proxy.csv` on first startup. The original SQL, notebook, screenshot, report and PBIX assets remain under the original project folders.
