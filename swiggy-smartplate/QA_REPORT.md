# SWIGGY SMARTPLATE - QA Report

## 1. Project audit summary

The application was executed, inspected and audited end to end. It contains a React/Vite frontend, FastAPI backend, SQLite database, synthetic proxy dataset, and CSV/PDF export services.

## 2. Modules identified

8 modules:

1. Executive Dashboard
2. Smart Restaurant Finder
3. Value-for-Money Analyzer
4. Locality Intelligence
5. Cuisine Gap Detector
6. Business Opportunity Analyzer
7. Restaurant Explorer
8. Reports

## 3. Feature coverage matrix

| Area | Implemented | Tested |
|---|---|---|
| Dashboard KPIs and charts | Yes | Yes |
| Dashboard filters and reset | Yes | Yes |
| Transparent recommendation engine | Yes | Yes |
| Vegetarian preference | Yes, data-supported | Yes |
| Value scatter and ranking | Yes | Yes |
| Locality analytics | Yes | Yes |
| Cuisine analytics | Yes | Yes |
| Opportunity analytics | Yes | Yes |
| Search, sort, pagination | Yes | Yes |
| Restaurant details modal | Yes | Yes |
| Restaurant comparison | Yes | Yes |
| Filtered CSV export | Yes | Yes |
| Analysis PDF export | Yes | Yes |
| Opportunity PDF export | Yes | Yes |
| Dark/light theme | Yes | Yes |
| Mobile sidebar | Yes | Yes |

## 4. Test totals

- Backend/data Pytest cases: 16 passed
- Frontend Vitest cases: 2 passed
- Reusable Playwright cases: 3 passed
- Additional live Chromium workflow/check groups: 12 passed
- Total executed and passed test cases/groups: 33
- Blocked/not executed cases: 5
- Coverage: 8/8 modules; all supported API and export workflows

## 5. Bugs discovered and fixed

| Bug | Severity | Root cause | Fix |
|---|---|---|---|
| Recommendation POST failed in Chromium | Critical | API base used `localhost` while UI used `127.0.0.1` | Unified frontend API origin and explicit CORS origins |
| Recommendation API returned HTTP 500 | Critical | Missing ratings serialized as `NaN` | Normalized missing ratings to zero-safe values before JSON serialization |
| Dashboard/database counts differed | High | Duplicate combinations remained in raw SQLite source | Deduplicated ingestion and regenerated dataset/database |
| Invalid ratings remained in source | High | Synthetic generator stored invalid zero ratings | Missing ratings are now blank/NULL in the source and excluded from rating averages |
| Dashboard export ignored filters | Medium | Export link used the unfiltered endpoint | Export URL now includes active locality, cuisine, rating and cost filters |
| Explorer had no details action | Medium | Cards lacked detail event/UI | Added detail modal and close action |
| Business report opened the general report | Medium | Reports action reused generic PDF URL | Added dedicated `/api/export/opportunities/pdf` |

## 6. API testing

Tested:

- `GET /api/health`
- `GET /api/dashboard`
- `GET /api/restaurants`
- `GET /api/restaurants/{id}`
- `POST /api/recommendations`
- `GET /api/value-analysis`
- `GET /api/locality-analysis`
- `GET /api/cuisine-analysis`
- `GET /api/business-opportunities`
- `POST /api/compare`
- `GET /api/export/csv`
- `GET /api/export/pdf`
- `GET /api/export/opportunities/pdf`

Valid, invalid, empty-result, pagination, SQL-injection-shaped input, missing record, and filtering cases were executed.

## 7. Database validation

- SQLite database loaded successfully
- 600-row generated source deduplicated during ingestion
- Duplicate listing combinations: 0 after rebuild
- Invalid rating values: 0
- Invalid cost values: 0
- Independently calculated dashboard count, rating and cost compared successfully with SQLite values

## 8. Calculation validation

Verified:

- Recommendation formula returns the documented weighted result
- Ranking uses descending recommendation score
- Value score uses 55% normalized rating and 45% median-cost affordability
- Locality counts and averages
- Cuisine counts
- Opportunity factors and score values
- Filtered dashboard results

## 9. Browser testing

Chromium-based browser testing passed for:

- Executive dashboard
- Recommendation workflow
- Explorer search
- Restaurant details modal
- Compare flow
- Empty search state
- Eight navigation destinations
- CSV/PDF URL generation
- Desktop and mobile rendering
- Dark/light control

Tested viewport widths:

- 1920x1080: no horizontal overflow
- 1366x768: no horizontal overflow
- 768x1024: no horizontal overflow
- 390x844: no horizontal overflow
- 360x640: no horizontal overflow

## 10. Security testing

Passed:

- SQLAlchemy/Pandas parameterized access and literal search behavior
- SQL-injection-shaped locality input returned an empty result, not data leakage
- Negative rating and budget validation
- Excessive page-size validation
- Missing/invalid restaurant ID handling
- File exports use fixed server-side names, not unsafe paths

## 11. Performance

- Dashboard API response latency: approximately 135 ms in local benchmark
- Frontend production build completed successfully
- Production npm audit: 0 vulnerabilities

## 12. Blocked or not executed

The following environment-dependent scenarios were not executed as destructive service-interruption tests:

- Empty database startup against a fully erased database after code removal
- Backend unavailable for all analysis modules
- Database file unavailable while the backend is running
- Network interruption and refresh recovery
- Firefox and Safari cross-browser execution
- Automated visual pixel comparison

These are disclosed as BLOCKED/NOT TESTED rather than passed.

## 13. Remaining known issues

- Only Chromium was available for real browser automation
- The original requested Tailwind package was not adopted; the interface uses equivalent local CSS and remains responsive
- Production bundle has a Vite chunk-size advisory; it does not affect execution
- Backend uses deprecation warnings for `@app.on_event("startup")`

## 14. Release decision

# READY FOR COMPETITION DEMONSTRATION

All implemented and feasible supported workflows passed. Critical and high-severity defects found during QA were fixed and retested.
