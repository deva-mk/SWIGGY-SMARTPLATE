# IN SWIGGY SMARTPLATE
### AI-Powered India-Wide Restaurant Discovery and Local Market Intelligence System

<p align="center">
  **Discover Smarter. Analyze Better. Explore Across India.**
</p>

---

## 📌 Overview

**SWIGGY SMARTPLATE** is an AI-powered restaurant discovery and business intelligence platform designed to provide geographic insights, intelligent restaurant recommendations, affordability analysis, and market opportunity identification across India. AI-Powered Geographic Market Intelligence and Restaurant Expansion Opportunity Detection Platform

An intelligent analytics platform that identifies underserved localities, analyzes restaurant and cuisine representation, evaluates affordability, and recommends potential restaurant expansion opportunities across India.

The platform combines geographic intelligence with restaurant analytics to help users explore Indian states, Union Territories, districts, cities, towns, and localities.

It enables customers to discover suitable restaurants based on budget, cuisine, ratings, and location while helping business teams identify potential market opportunities through data-driven analysis.

Unlike conventional restaurant analytics systems that focus on a limited set of restaurant records, SWIGGY SMARTPLATE aims to provide an India-wide geographic exploration framework with a separate restaurant coverage verification system.

## 🎯 Problem Statement

Restaurant discovery and market analysis face several challenges:

- Limited geographic coverage in conventional restaurant datasets.
- Difficulty discovering restaurants across different Indian cities and localities.
- Lack of comprehensive locality-level restaurant intelligence.
- Difficulty identifying affordable and highly rated restaurants.
- Limited visibility into cuisine representation across geographic regions.
- Challenges in identifying potential restaurant onboarding opportunities.
- Lack of distinction between geographic locations and verified restaurant serviceability.

## 💡 Proposed Solution

SWIGGY SMARTPLATE addresses these challenges through an integrated geographic intelligence, restaurant recommendation, and business analytics platform.

The system combines geographic datasets, restaurant information, data processing, recommendation techniques, and interactive visualizations.

The platform provides two major intelligence layers:

### 1. Geographic Intelligence
- India-wide geographic exploration.
- State and Union Territory selection.
- District and city discovery.
- Locality and neighborhood search.
- PIN code-based location search.
- Interactive geographic visualization.

### 2. Restaurant and Business Intelligence
- Smart restaurant recommendations.
- Value-for-money analysis.
- Locality-wise restaurant analytics.
- Cuisine representation analysis.
- Restaurant coverage verification.
- Business opportunity identification.

## 🌏 India-Wide Geographic Coverage

SWIGGY SMARTPLATE is designed to support geographic exploration across:

- **28 Indian States**
- **8 Union Territories**
- Districts and administrative divisions.
- Cities and towns.
- Municipalities and populated places.
- Localities and neighborhoods.
- Indian PIN codes and post offices.

### Geographic Search Hierarchy

```text
                    INDIA
                      |
          +-----------+-----------+
          |                       |
        STATES              UNION TERRITORIES
          |                       |
          +-----------+-----------+
                      |
                   DISTRICTS
                      |
                 CITIES / TOWNS
                      |
               LOCALITIES / AREAS
                      |
                   PIN CODES
```

Users can explore locations using hierarchical selection or direct search.

**Important:** Geographic availability does not automatically indicate Swiggy restaurant availability. Restaurant serviceability must be independently verified.

## ✨ Key Features

### 1. India-Wide Geographic Explorer

- Explore Indian states and Union Territories.
- Discover districts, cities, and towns.
- Search localities and neighborhoods.
- Search using Indian PIN codes.
- Explore geographic hierarchies.
- View available geographic coordinates.
- Interactive India map visualization.

### 2. Executive Analytics Dashboard

- Total restaurants analyzed.
- Average restaurant rating.
- Average approximate cost.
- Cuisine category distribution.
- State-wise geographic statistics.
- City-wise restaurant distribution.
- Locality-level restaurant analytics.
- Restaurant affordability visualization.

### 3. Smart Restaurant Finder

- Location-based restaurant discovery.
- Cuisine preference filtering.
- Budget-based recommendations.
- Minimum rating selection.
- Value-for-money ranking.
- Explainable recommendation scores.

### 4. Value-for-Money Analyzer

- Restaurant rating versus cost analysis.
- Affordable high-rated restaurant identification.
- Expensive low-rated restaurant identification.
- Restaurant value comparison.
- Geographic affordability analysis.

### 5. Locality Intelligence

- State-wise restaurant distribution.
- District-level restaurant analysis.
- City-wise locality comparison.
- Locality-level restaurant availability.
- Average rating comparison.
- Average cost analysis.
- Potential underserved market identification.

### 6. Cuisine Gap Detector

- Popular cuisine identification.
- Underrepresented cuisine identification.
- Cuisine distribution across states.
- City-wise cuisine comparison.
- Cuisine affordability analysis.
- Potential cuisine opportunities.

### 7. Business Opportunity Analyzer

- Geographic market analysis.
- Localities with limited verified restaurant representation.
- Affordable restaurant availability gaps.
- Underrepresented cuisine identification.
- Opportunity scoring.
- Explainable business recommendations.

### 8. Restaurant Explorer

- Search restaurants across available records.
- State, district, city, and locality filters.
- PIN code-based filtering.
- Rating-based sorting.
- Cost-based sorting.
- Restaurant details.
- Restaurant comparison.

### 9. Restaurant Coverage Intelligence

Maintain a distinction between geographic records and verified Swiggy restaurant coverage.

Coverage classifications:

| Status | Meaning |
|---|---|
| VERIFIED_COVERAGE | Verified restaurant coverage |
| NO_VERIFIED_RESTAURANTS | No verified restaurant records found |
| UNKNOWN | Coverage information unavailable |
| NOT_VERIFIED | Coverage has not been checked |

### 10. Report Generation

- India-wide geographic coverage reports.
- State-wise analytical reports.
- District-wise reports.
- City-wise reports.
- Locality-wise reports.
- Restaurant data exports.
- CSV and PDF downloads.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend | React.js, Vite, JavaScript |
| UI Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | SQLite / PostgreSQL, SQLAlchemy |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Visualization | Recharts, Plotly |
| Geographic Mapping | Leaflet, React Leaflet |
| Geographic Data | OpenStreetMap, Local Government Directory, India Post datasets |
| API Communication | REST APIs |
| Testing | Pytest, Vitest, Playwright |
| Development Tools | VS Code, Git, GitHub |

## 🏗️ System Architecture

```text
             GEOGRAPHIC DATA SOURCES
                       |
          +------------+------------+
          |            |            |
          v            v            v
         LGD       OPENSTREETMAP  INDIA POST
          |            |            |
          +------------+------------+
                       |
                       v
             GEOGRAPHIC DATA PIPELINE
                       |
             DATA CLEANING & VALIDATION
                       |
                       v
               GEOGRAPHIC DATABASE
                       |
                       |
       RESTAURANT DATA / VERIFIED RECORDS
                       |
                       v
                RESTAURANT DATABASE
                       |
             +---------+---------+
             |                   |
             v                   v
        DATA ANALYTICS      RECOMMENDATION
             |                 ENGINE
             +---------+---------+
                       |
                       v
                 FASTAPI BACKEND
                       |
                       v
                 REACT FRONTEND
                       |
          +------------+------------+
          |                         |
          v                         v
    GEOGRAPHIC                 BUSINESS
    INTELLIGENCE               INTELLIGENCE
          |                         |
          v                         v
    INDIA MAP                 ANALYTICS
    LOCATION SEARCH           DASHBOARDS
```

## 📂 Project Structure

```text
SWIGGY-SMARTPLATE/
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── layouts/
│   │   ├── services/
│   │   ├── hooks/
│   │   └── utils/
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── analytics/
│   │   ├── geography/
│   │   └── database/
│   ├── datasets/
│   │   ├── geographic/
│   │   └── restaurants/
│   ├── requirements.txt
│   └── main.py
│
├── tests/
│   ├── frontend/
│   ├── backend/
│   ├── e2e/
│   └── data/
│
├── test-results/
│
├── INDIA_GEOGRAPHIC_COVERAGE_REPORT.md
├── QA_REPORT.md
└── README.md
```

*The final directory structure may vary according to the implemented architecture.*

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10+
- Node.js and npm
- Git
- Visual Studio Code

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/SWIGGY-SMARTPLATE.git

cd SWIGGY-SMARTPLATE
```

### Step 2: Backend Setup

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 3: Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

### Step 4: Geographic Data Initialization

Run the geographic ingestion command provided by the project.

Example command (adjust according to the implemented script):

```bash
python -m app.geography.ingest
```

This pipeline is responsible for importing, validating, and updating available geographic records.

Refer to the project configuration and documentation for the actual supported command and source datasets.

## 🔌 API Endpoints

### Geographic APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/geography/states` | List states and UTs |
| GET | `/api/geography/districts` | Retrieve districts |
| GET | `/api/geography/cities` | Retrieve cities and towns |
| GET | `/api/geography/localities` | Retrieve localities |
| GET | `/api/geography/pincodes` | Search PIN codes |
| GET | `/api/geography/search` | Search geographic locations |
| GET | `/api/geography/hierarchy` | Retrieve location hierarchy |
| GET | `/api/geography/coverage` | Geographic coverage information |
| GET | `/api/geography/map-data` | Geographic map information |
| GET | `/api/geography/statistics` | Geographic statistics |

### Restaurant and Analytics APIs

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Backend health |
| GET | `/api/dashboard` | Dashboard analytics |
| GET | `/api/restaurants` | Restaurant listing |
| GET | `/api/restaurants/{id}` | Restaurant details |
| POST | `/api/recommendations` | Generate recommendations |
| GET | `/api/value-analysis` | Value analysis |
| GET | `/api/locality-analysis` | Locality analytics |
| GET | `/api/cuisine-analysis` | Cuisine analysis |
| GET | `/api/business-opportunities` | Business opportunities |
| POST | `/api/compare` | Restaurant comparison |
| GET | `/api/export/csv` | CSV export |
| GET | `/api/export/pdf` | PDF export |

*API routes should be verified against the actual deployed backend implementation.*

## 📊 Data Sources and Methodology

The platform is designed to integrate geographic and restaurant-related information from multiple sources.

### Geographic Data Sources

- **Local Government Directory (LGD):** Administrative boundaries and administrative divisions.
- **OpenStreetMap:** Geographic features, populated places, neighborhoods, and coordinates.
- **India Post:** PIN codes and post office information.
- **Other verified public datasets:** Additional geographic information where available.

### Restaurant Data

Restaurant analysis uses available restaurant records containing attributes such as:

- Restaurant name.
- Location.
- Cuisine categories.
- Customer ratings.
- Approximate cost.
- Other available restaurant attributes.

### Analytical Workflow

1. Geographic data collection.
2. Restaurant data collection.
3. Data cleaning and preprocessing.
4. Geographic normalization.
5. Database integration.
6. Exploratory Data Analysis.
7. Restaurant recommendation scoring.
8. Affordability analysis.
9. Cuisine representation analysis.
10. Geographic market opportunity identification.
11. Interactive visualization.

## 🔍 Data Integrity and Transparency

SWIGGY SMARTPLATE maintains separate geographic and restaurant datasets.

Important distinctions:

- Geographic records do not automatically represent Swiggy serviceable locations.
- Restaurant proxy datasets must be identified as proxy data.
- Synthetic data must be explicitly labelled.
- Verified Swiggy restaurant coverage must have a reliable supporting source.
- Restaurant representation does not establish actual customer demand.
- Missing geographic records must not be fabricated.
- Source attribution and data update dates should be maintained.

## 🧪 Testing and Quality Assurance

The platform is designed for comprehensive software testing.

Testing categories:

- Frontend component testing.
- Backend API testing.
- Geographic database validation.
- Location hierarchy testing.
- PIN code search testing.
- Map visualization testing.
- Restaurant recommendation testing.
- Analytics calculation verification.
- Integration testing.
- End-to-end workflow testing.
- Responsive design testing.
- Security testing.
- Performance testing.
- CSV and PDF export validation.

Testing tools:

- Pytest
- Vitest
- React Testing Library
- Playwright
- FastAPI TestClient

Test execution results and unresolved issues should be recorded in:

- `QA_REPORT.md`
- `INDIA_GEOGRAPHIC_COVERAGE_REPORT.md`

## 🚀 Expected Impact

### For Customers

- Easier geographic restaurant discovery.
- Budget-conscious restaurant recommendations.
- Improved cuisine exploration.
- Better restaurant comparisons.
- Location-based food discovery.

### For Business Teams

- Wider geographic market visibility.
- Locality-level restaurant intelligence.
- Geographic affordability analysis.
- Identification of underrepresented cuisines.
- Data-driven restaurant onboarding opportunities.

## 🔮 Future Enhancements

- Authorized real-time Swiggy data integration.
- Verified restaurant serviceability integration.
- Live restaurant availability.
- Live menu and pricing integration.
- Customer review sentiment analysis.
- Food demand forecasting using actual transaction data.
- Advanced machine learning recommendation models.
- State-wise and district-wise market forecasting.
- Advanced geospatial analytics.
- Mobile application integration.
- Scalable cloud-based deployment.

## ⚠️ Project Disclaimer

SWIGGY SMARTPLATE is an independent academic and prototype project developed for analytical and educational purposes.

It is not an official Swiggy product and is not affiliated with, endorsed by, or operated by Swiggy Limited.

The Swiggy name is used only to describe the intended business problem and project context.

All geographic and restaurant analysis depends on the datasets actually integrated
