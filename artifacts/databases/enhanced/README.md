# Grazioso Salvare Animal Rescue Database Service & Dashboard (Enhanced)

**Course:** CS 499: Computer Science Capstone  
**Institution:** Southern New Hampshire University  
**Student:** Mohannad Abuimeish  
**Category:** Category Three – Databases (Milestone Four)  
**Artifact Origin:** CS 340: Client/Server Development (August 2026)

---

## 1. Project Overview & Architectural Evolution

This project is the production-grade database enhancement of the **Grazioso Salvare Animal Shelter Dashboard and MongoDB CRUD API**, originally developed in **CS 340: Client/Server Development**. In its baseline academic form (`CRUD_Python_Module.py` and `ProjectTwoDashboard.ipynb`), the application embedded plaintext database credentials (`aacuser` / `SNHU1234!`) directly in notebook code, constructed MongoDB connection strings via raw `%`-formatting, executed unindexed full collection scans (`COLLSCAN`) with unanchored `$regex` patterns, lacked schema validation, and pulled the entire MongoDB collection into client-side Pandas DataFrames for filtering and visualization.

To meet enterprise database engineering and security standards, this artifact was re-engineered into a **layered, authenticated, and index-optimized MongoDB data service** backed by **FastAPI**, **Pydantic v2**, **PyJWT / bcrypt**, **MongoDB `$jsonSchema` validation**, **Compound ESR B-tree Indexes**, and **Server-Side Aggregation Pipelines**.

```
+--------------------------------------------------------------------------------+
|                         CLIENT / API & DASHBOARD LAYER                         |
|  FastAPI REST API (src/api.py)  |  Enhanced Plotly Dash (src/dashboard.py)     |
+--------------------------------------------------------------------------------+
                                         |
                                         v
+--------------------------------------------------------------------------------+
|                     SECURITY & VALIDATION BOUNDARY                             |
|  - Environment Config (src/config.py + .env, urllib.parse.quote_plus)          |
|  - JWT Bearer Auth + bcrypt Hashing + RBAC (admin / trainer / viewer)          |
|  - Pydantic v2 DTOs & NoSQL Operator Injection Sanitizer (src/schemas.py)      |
+--------------------------------------------------------------------------------+
                                         |
                                         v
+--------------------------------------------------------------------------------+
|                  DATA ACCESS & OPTIMIZATION LAYER (src/database.py)            |
|  AnimalShelterRepository:                                                      |
|  - Compound ESR Index (idx_rescue_esr): animal_type + sex + breed + age_weeks  |
|  - Server-Side Aggregation Pipelines ($match, $group, $sort, $project, $facet) |
|  - Collection-Level MongoDB $jsonSchema Validator (strict / error)             |
+--------------------------------------------------------------------------------+
```

---

## 2. Key Database & Security Enhancements

### A. Credential Isolation & Zero-Trust Authentication (RBAC)
* **Environment Secret Management (`src/config.py`):** Removed all hardcoded usernames, passwords, and connection strings. Configuration is loaded through `pydantic-settings` from `.env` / environment variables, with `urllib.parse.quote_plus` safely encoding credentials.
* **bcrypt + JWT Authentication (`src/security.py`):** User credentials in the `users` collection store salted `bcrypt` digests (cost factor 12). Authenticated sessions issue signed `HS256` JSON Web Tokens with expiration (`exp`), subject (`sub`), and `role` claims.
* **Role-Based Access Control (RBAC):**
  * `viewer`: Read-only access to `/animals`, `/rescue/{type}`, `/rescue/{type}/aggregated`, and `/rescue/{type}/summary`.
  * `trainer`: Read access plus `POST /animals`, `PATCH /animals/{animal_id}`, and `GET /rescue/{type}/explain`.
  * `admin`: Full CRUD permissions including `DELETE /animals/{animal_id}`.

### B. Defense-in-Depth Schema Validation & NoSQL Injection Prevention
* **Pydantic v2 Input Validation (`src/schemas.py`):** Strict DTOs (`AnimalCreate`, `AnimalUpdate`, `RescueAnimalFilter`) enforce bounded coordinates (`location_lat` in $[-90, 90]$, `location_long` in $[-180, 180]$), non-negative ages, regex-validated `animal_id`, and `extra="forbid"`.
* **NoSQL Operator Sanitizer (`sanitize_filter`):** Rejects `$`-prefixed MongoDB operators (`$where`, `$ne`, `$gt`, `$regex`) and dotted nested field paths in dynamic queries, restricting callers to allowlisted scalar equality fields.
* **Database-Level `$jsonSchema` Enforcement (`ANIMAL_JSON_SCHEMA`):** Enforces required fields, BSON types, and numeric bounds inside `mongod` itself (`validationLevel="strict"`, `validationAction="error"`), guaranteeing data integrity even against direct database writes.

### C. Compound ESR B-Tree Indexing (`COLLSCAN` $\rightarrow$ `IXSCAN`)
* **Legacy Bottleneck:** Unanchored case-insensitive `$regex` breed queries forced MongoDB to scan every document in the collection (`COLLSCAN`).
* **ESR Index Design (`idx_rescue_esr`):** Engineered a compound index following MongoDB's **Equality-Sort-Range (ESR)** rule:
  1. `animal_type` (Equality)
  2. `sex_upon_outcome` (Equality)
  3. `breed` (Discrete `$in` index bounds)
  4. `age_upon_outcome_in_weeks` (Range `$gte` / `$lte`)
* **Additional Indexes:** `ux_animal_id` (unique index on `animal_id`), `idx_breed_outcome` (`breed` + `outcome_type`), and `idx_age_weeks`.

### D. Server-Side MongoDB Aggregation Pipelines
* **Rescue Candidate Aggregation (`get_rescue_candidates_aggregated`):** Uses `$match` $\rightarrow$ `$group` $\rightarrow$ `$sort` $\rightarrow$ `$project` (`$round`, `$slice`) inside `mongod` to compute breed candidate counts, age statistics, and sample records without loading full datasets into Python memory.
* **Multi-Faceted Dashboard Summary (`get_dashboard_summary_facet`):** Uses `$facet` to compute breed distribution, outcome breakdown, and aggregate age metrics in a single database round-trip.

---

## 3. Empirical MongoDB Performance Benchmark ($N = 10,000$ Documents)

Measured against a live local `mongod` instance (`src/benchmark.py`) using `.explain("executionStats")` and median latencies across 10 trials:

| Rescue Profile | Docs Returned | `COLLSCAN` Examined | `IXSCAN` Examined | Scan Reduction | `COLLSCAN` Median (ms) | `IXSCAN` Median (ms) | Query Speedup | Index Used |
|:---|---:|---:|---:|---:|---:|---:|---:|:---|
| **Water Rescue** | 67 | 10,000 | **67** | **99.33%** | 2.408 ms | **0.500 ms** | **4.81x** | `idx_rescue_esr` |
| **Mountain Rescue** | 109 | 10,000 | **109** | **98.91%** | 2.774 ms | **0.910 ms** | **3.05x** | `idx_rescue_esr` |
| **Disaster Tracking** | 214 | 10,000 | **214** | **97.86%** | 3.778 ms | **1.913 ms** | **1.98x** | `idx_rescue_esr` |

### Client-Side Pandas vs. Server-Side Aggregation Pipeline
| Execution Strategy | Median Latency (ms) | Relative Speedup |
|:---|---:|---:|
| Client-Side Full-Collection Fetch + Pandas `groupby` | 29.033 ms | 1.00x (Baseline) |
| Server-Side MongoDB Aggregation Pipeline (`$match` + `$group` + `$project`) | **1.871 ms** | **15.52x faster** |

---

## 4. Directory Structure

```
enhanced/
├── .env.example                 # Safe environment variable template
├── .gitignore                   # Excludes .env, .venv, and caches
├── requirements.txt             # Pinned Python dependencies
├── README.md                    # Technical documentation and benchmark report
├── src/
│   ├── __init__.py
│   ├── config.py                # Environment configuration & safe URI builder
│   ├── schemas.py               # Pydantic v2 DTOs, $jsonSchema, NoSQL sanitizer
│   ├── security.py              # bcrypt hashing, HS256 JWT tokens, RBAC guards
│   ├── database.py              # AnimalShelterRepository, ESR indexes, aggregations
│   ├── api.py                   # FastAPI REST endpoints with OpenAPI docs
│   ├── dashboard.py             # Enhanced Plotly Dash dashboard (zero hardcoded secrets)
│   ├── seed.py                  # Deterministic 10,000-record AAC dataset seeder
│   └── benchmark.py             # COLLSCAN vs. IXSCAN & aggregation benchmark runner
└── tests/
    ├── __init__.py
    ├── conftest.py              # Isolated MongoDB test fixtures & FastAPI TestClient
    ├── test_schemas_security.py # Validation, NoSQL injection, bcrypt, and JWT tests
    ├── test_database.py         # CRUD, $jsonSchema, IXSCAN explain(), aggregation tests
    └── test_api.py              # End-to-end auth, RBAC, and analytics endpoint tests
```

---

## 5. Setup, Testing, and Execution

### Prerequisites
* Python 3.12+
* Running MongoDB instance (`mongod` on `localhost:27017` or configured via `.env`)

### Installation & Environment Setup
```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Run Automated Test Suite (27 Unit & Integration Tests)
```bash
PYTHONPATH=. pytest -v
```

### Seed Database & Run `explain("executionStats")` Benchmark
```bash
PYTHONPATH=. python -m src.seed --count 10000
PYTHONPATH=. python -m src.benchmark
```

### Launch FastAPI Service & Dash Dashboard
```bash
# Start REST API (interactive Swagger UI at http://127.0.0.1:8000/docs)
PYTHONPATH=. uvicorn src.api:app --host 127.0.0.1 --port 8000

# Start Enhanced Dash Dashboard (http://127.0.0.1:8050)
PYTHONPATH=. python -m src.dashboard
```
