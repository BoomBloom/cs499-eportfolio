# CS 499 Milestone Four: Databases Enhancement Narrative
**Course:** CS 499 Computer Science Capstone  
**Institution:** Southern New Hampshire University  
**Student:** Mohannad Abuimeish  
**Date:** November 26, 2026  
**Artifact Origin:** CS 340 Client/Server Development  
**Category:** Databases  

---

## 1. Artifact Description
The artifact selected for the Databases enhancement is the **Grazioso Salvare Animal Shelter Dashboard and MongoDB CRUD Service**, originally created in **CS 340: Client/Server Development** in August 2026 (Abuimeish, 2026a; SNHU, n.d.). The application was designed for Grazioso Salvare—an international rescue-dog training organization—to query the Austin Animal Center (AAC) Outcomes dataset stored in MongoDB, identify canine candidates suited for three specialized rescue disciplines (Water Rescue, Mountain/Wilderness Rescue, and Disaster/Individual Tracking), and display matching profiles in an interactive Plotly Dash data table, breed distribution chart, and Leaflet geolocation map.

In its baseline academic state (`CRUD_Python_Module.py` and `ProjectTwoDashboard.ipynb`), the system consisted of a 67-line PyMongo wrapper class (`AnimalShelter`) paired with a single-notebook Dash client. Although the baseline implementation satisfied the introductory requirements of CS 340, a critical code review during Milestone One revealed four severe database engineering, security, and performance deficiencies:
1. **Plaintext Credential Exposure and Insecure URI Construction:** The Dash notebook hardcoded administrative database credentials directly in source code (`username = "aacuser"`, `password = "SNHU1234!"`), and the CRUD module interpolated them using unsafe `%`-string formatting without URL-escaping.
2. **Absence of Authentication, Authorization, and Injection Controls:** The data layer exposed unrestricted `update_many` and `delete_many` operations with zero role-based access control (RBAC), and accepted raw dictionary queries susceptible to NoSQL operator injection (e.g., `$where` or `$ne`).
3. **Unindexed Full Collection Scans (`COLLSCAN`):** Neither `CRUD_Python_Module.py` nor the database setup defined B-tree indexes. Furthermore, rescue queries relied on unanchored, case-insensitive `$regex` expressions that forced MongoDB to scan every document in the collection (`COLLSCAN`), resulting in poor scalability.
4. **Absence of Schema Validation and Server-Side Aggregation:** The database enforced no collection-level `$jsonSchema` rules, and the dashboard fetched the entire MongoDB collection (`db.read({})`) into client-side Pandas DataFrames for grouping and visualization.

---

## 2. Justification of Artifact Inclusion and Detailed Improvements
I selected the Grazioso Salvare MongoDB artifact for my ePortfolio because enterprise software systems depend on database layers that are simultaneously **secure by default**, **structurally validated**, and **query-optimized** at scale (Abuimeish, 2026a; Kleppmann, 2017; MongoDB, Inc., 2024). Identifying rescue candidates from shelter outcome records models real-world multi-attribute analytical workloads found in logistics, healthcare triage, and cloud SaaS platforms. Elevating a brittle academic PyMongo script into an authenticated, schema-enforced, index-backed data service directly showcases my competence in backend data engineering, query optimization, and defensive security.

To transform this artifact into an industry-ready solution aligned with my Module One enhancement plan, I implemented four comprehensive enhancements:

### A. Credential Isolation, JWT Authentication, and Role-Based Access Control (RBAC)
To eliminate hardcoded secrets and unrestricted data mutations, I separated configuration and identity verification into dedicated modules:
* **Environment-Isolated Configuration (`src/config.py`):** Using `pydantic-settings` and `python-dotenv`, all database hostnames, ports, credentials, and signing secrets are loaded exclusively from environment variables (`.env`, excluded via `.gitignore`, with `.env.example` provided for reproducible setup). Connection URIs are constructed using `urllib.parse.quote_plus` rather than raw string interpolation.
* **bcrypt Password Hashing & HS256 JWT Tokens (`src/security.py`):** User credentials are stored in a dedicated `users` collection as salted `bcrypt` hashes (cost factor 12). Upon login (`POST /auth/login`), the FastAPI service issues signed HMAC-SHA256 JSON Web Tokens carrying subject (`sub`), role (`role`), issued-at (`iat`), and expiration (`exp`) claims.
* **Least-Privilege RBAC Guards:** Protected API endpoints enforce role policies via FastAPI dependency injection (`require_roles`): `viewer` accounts may read records and analytics; `trainer` accounts may create/update animal records and inspect execution plans; and only `admin` accounts may execute `DELETE` operations.

### B. Defense-in-Depth Schema Validation & NoSQL Injection Prevention
To prevent malformed records and adversarial query payloads from reaching MongoDB:
* **Pydantic v2 DTOs (`src/schemas.py`):** Created strict Data Transfer Objects (`AnimalCreate`, `AnimalUpdate`, `RescueAnimalFilter`) with `extra="forbid"`, regex-validated `animal_id` identifiers, geographic coordinate bounds (`location_lat` in $[-90, 90]$, `location_long` in $[-180, 180]$), and cross-field validation ensuring `min_age_weeks <= max_age_weeks`.
* **NoSQL Operator Injection Sanitizer (`sanitize_filter`):** Dynamic read queries pass through a recursive validator that rejects any `$`-prefixed MongoDB operator (`$where`, `$ne`, `$gt`, `$regex`) and dotted path traversal, limiting external filters strictly to allowlisted scalar fields.
* **MongoDB Collection-Level `$jsonSchema` Validation (`ANIMAL_JSON_SCHEMA`):** Applied a strict database-engine validator (`validationLevel="strict"`, `validationAction="error"`) via `create_collection` / `collMod`. Even if a script bypasses the Python API and writes directly to MongoDB, `mongod` rejects documents with missing required fields, wrong BSON types, or out-of-range coordinates and ages.

### C. Compound ESR B-Tree Indexing (`COLLSCAN` $\rightarrow$ `IXSCAN`)
To eliminate full collection scans, I designed four indexes in `AnimalShelterRepository.ensure_indexes()`, highlighted by:
* **`ux_animal_id`:** Unique B-tree index on `animal_id` enforcing entity uniqueness and $O(\log n)$ point lookups.
* **`idx_rescue_esr`:** A four-field compound index `(animal_type, sex_upon_outcome, breed, age_upon_outcome_in_weeks)` structured according to MongoDB's **Equality-Sort-Range (ESR)** indexing rule (MongoDB, Inc., 2024). By converting legacy unanchored `$regex` breed patterns into discrete `$in` breed sets paired with equality predicates (`animal_type`, `sex_upon_outcome`) and a trailing range predicate (`age_upon_outcome_in_weeks`), MongoDB's query planner selects `IXSCAN` with tight index bounds instead of scanning the entire collection.
* **`idx_breed_outcome` & `idx_age_weeks`:** Supporting analytical grouping and age-range lookups.

### D. Server-Side MongoDB Aggregation Pipelines & FastAPI / Dash Modernization
Instead of loading every record into Python memory (`db.read({})`) and aggregating with Pandas:
* **Grouped Breed Summary Pipeline (`get_rescue_candidates_aggregated`):** Chains `$match` (leveraging `idx_rescue_esr`) $\rightarrow$ `$group` (computing `total_candidates`, `average_age_weeks`, `min_age_weeks`, `max_age_weeks`, and candidate snapshots) $\rightarrow$ `$sort` $\rightarrow$ `$project` (`$round` and `$slice` top 5 sample records) directly inside the MongoDB engine.
* **Single-Round-Trip `$facet` Dashboard Pipeline (`get_dashboard_summary_facet`):** Executes `breed_distribution`, `outcome_breakdown`, and `age_stats` concurrently in one database round-trip.
* **Enhanced Dash UI & Automated PyTest Suite:** Refactored the Dash dashboard (`src/dashboard.py`) to consume `AnimalShelterRepository` and server-side `$facet` aggregations without hardcoded credentials, and authored 27 automated unit and integration tests (`pytest`) achieving a **100% pass rate** against a live local `mongod` instance.

---

### Architectural and Database Performance Comparison

| Architectural Dimension | Baseline Implementation (CS 340) | Enhanced Implementation (CS 499) |
|:---|:---|:---|
| **Credential Storage** | Plaintext `username`/`password` in notebook | `.env` / `pydantic-settings` + `quote_plus` URI escaping |
| **Authentication & RBAC** | None; unrestricted open CRUD access | Salted `bcrypt` hashes + `HS256` JWT + RBAC (`admin`/`trainer`/`viewer`) |
| **Injection & Input Defense** | Raw dictionary passthrough; no validation | Pydantic v2 DTOs + `sanitize_filter` blocking `$` operators |
| **Database Schema Integrity** | Schemaless; arbitrary corrupt writes allowed | MongoDB `$jsonSchema` (`validationLevel="strict"`, `error`) |
| **Query Indexing Strategy** | None (100% `COLLSCAN` with `$regex`) | Compound ESR B-tree index (`idx_rescue_esr`) + unique `ux_animal_id` |
| **Aggregation Execution** | Client-side full fetch + Pandas `groupby` | Server-side MongoDB Aggregation Pipelines (`$match`, `$group`, `$facet`) |
| **Automated Verification** | 0 automated tests | **27 PyTest unit & integration tests (100% pass rate)** |

### Empirical MongoDB `.explain("executionStats")` Benchmark ($N = 10,000$ Documents)

Executed via `src/benchmark.py` against a live local `mongod` instance seeded with 10,000 deterministic Austin Animal Center records (median latency across 10 trials):

| Workload / Rescue Profile | Docs Returned | `COLLSCAN` Docs Examined | `IXSCAN` Docs Examined | Scan Reduction | `COLLSCAN` Latency | `IXSCAN` Latency | Speedup |
|:---|---:|---:|---:|---:|---:|---:|---:|
| **Water Rescue** | 67 | 10,000 | **67** | **99.33%** | 2.408 ms | **0.500 ms** | **4.81x** |
| **Mountain Rescue** | 109 | 10,000 | **109** | **98.91%** | 2.774 ms | **0.910 ms** | **3.05x** |
| **Disaster Tracking** | 214 | 10,000 | **214** | **97.86%** | 3.778 ms | **1.913 ms** | **1.98x** |
| **Breed Aggregation (Water)** | 4 groups | Full Fetch + Pandas | Server Pipeline | Zero full transfer | 29.033 ms | **1.871 ms** | **15.52x** |

---

## 3. Alignment with Course Outcomes and Outcome-Coverage Updates
These enhancements fully satisfy the program outcomes planned for Category Three during Module One (Abuimeish, 2026a; SNHU, n.d.):

* **Course Outcome 3 (*Design and evaluate computing solutions that solve a given problem using algorithmic principles and computer science practices and standards appropriate to its solution, while managing the trade-offs involved in design choices*):**  
  I directly evaluated and managed core database engineering trade-offs. Compound B-tree indexes (`idx_rescue_esr`, `idx_breed_outcome`) consume additional RAM and incur $O(\log n)$ B-tree maintenance overhead on writes, yet reduce query scan volume by **97.86%–99.33%** (from 10,000 documents to exact result cardinality) and accelerate queries up to **4.81x**. Similarly, delegating grouping and statistical summarization to MongoDB's C++ aggregation engine eliminates transferring 10,000 raw documents across IPC/network sockets into Python memory, yielding a **15.52x** end-to-end speedup for dashboard analytics.

* **Course Outcome 4 (*Demonstrate an ability to use well-founded and innovative techniques, skills, and tools in computing practices for the purpose of implementing computer solutions that deliver value and accomplish industry-specific goals*):**  
  I transitioned a single-file academic script into a modular, containerized-ready service using industry-standard technologies: **FastAPI** with interactive OpenAPI documentation, **Pydantic v2** schema validation, **PyMongo** index and aggregation frameworks, **MongoDB `$jsonSchema`**, **PyTest** integration testing, and reproducible benchmarking (`src/benchmark.py`).

* **Course Outcome 5 (*Develop a security mindset that anticipates adversarial exploits in software architecture and designs to expose potential vulnerabilities, mitigate design flaws, and ensure privacy and enhanced security of data and resources*):**  
  I mitigated every major vulnerability identified in the Milestone One audit: hardcoded credentials were isolated into `.env` files, plaintext password risks were eliminated via salted `bcrypt` hashing, unauthorized endpoint mutations were blocked by `HS256` JWT verification and RBAC role guards, NoSQL injection (`$where`, `$ne`) was neutralized by `sanitize_filter`, and bulk deletion (`delete_many({})`) was replaced by targeted `animal_id` deletion.

* **Course Outcome 1 (*Employ strategies for building collaborative environments that enable diverse audiences to support organizational decision making in the field of computer science*):**  
  Auto-generated OpenAPI/Swagger schemas (`/docs`), structured repository layouts, deterministic dataset seeding (`src/seed.py`), and environment templates (`.env.example`) enable cross-functional backend engineers, QA testers, and shelter operations teams to onboard rapidly and collaborate around a single source of truth.

* **Course Outcome 2 (*Professional Oral, Written, and Visual Communications*):**  
  Clear technical documentation (`enhanced/README.md`), ASCII architectural diagrams, interactive Dash visualizations, and this empirical narrative communicate database trade-offs and security controls coherently to both technical reviewers and organizational stakeholders.

### Outcome-Coverage Plan Evaluation, Feedback Integration & Updates
In response to instructor feedback from Module One emphasizing **consistency between database filters and aggregation queries**, both `find_rescue_candidates()` and `get_rescue_candidates_aggregated()` invoke the single `build_rescue_mongo_query()` builder (`src/database.py`), guaranteeing identical `$in` breed sets, sex filters, and age-range bounds across raw document lookups, `.explain()` telemetry, and server-side analytics. With this Module Seven final polish complete, **all planned enhancements and course outcomes across Category One (Software Design & Engineering), Category Two (Algorithms & Data Structures), and Category Three (Databases) are fully implemented, verified, and integrated into the final ePortfolio**.

---

## 4. Reflection on the Engineering Process and Technical Challenges
Re-engineering the CS 340 artifact reinforced an essential lesson in database systems: **application correctness cannot rely solely on UI-level logic—data integrity, query scalability, and security must be enforced across every layer down to the database engine itself** (Kleppmann, 2017; OWASP Foundation, 2021). Building both an automated PyTest suite and a live `.explain("executionStats")` benchmark transformed abstract concepts like B-tree selectivity and pipeline pushdown into measurable engineering decisions.

During implementation, I encountered and resolved four substantive technical challenges:

### Challenge 1: Why Unanchored `$regex` Defeated B-Tree Indexing
In the original CS 340 notebook, breed filters used unanchored, case-insensitive regular expressions (`"$regex": "Labrador Retriever Mix|..."`, `"$options": "i"`). When profiling query plans, I observed that unanchored case-insensitive regexes cannot leverage B-tree index prefix bounds, causing MongoDB to fall back to expensive scans.  
**Resolution:** Following MongoDB's Equality-Sort-Range (ESR) rule, I refactored rescue profile breed filters into explicit `$in` breed arrays paired with equality fields (`animal_type`, `sex_upon_outcome`) and a trailing range predicate (`age_upon_outcome_in_weeks`), backed by the compound index `idx_rescue_esr`. Empirical `.explain("executionStats")` confirmed 100% index selectivity (`totalDocsExamined == nReturned`), cutting scanned documents from 10,000 down to 67–214.

### Challenge 2: FastAPI Dependency Injection Secret Mismatch During JWT Testing
During initial integration testing of `/rescue/water`, tokens minted by `/auth/login` immediately returned `401 Unauthorized` on protected routes. Tracing the failure revealed that `create_app()` injected the test `Settings` object into the login route, while `get_current_user` resolved `Depends(get_settings)` independently, reading a different cached `JWT_SECRET_KEY`.  
**Resolution:** I registered `app.dependency_overrides[get_settings] = lambda: cfg` inside the `create_app()` factory, ensuring all authentication dependencies and token issuers share one deterministic configuration graph in both test and production environments.

### Challenge 3: Enforcing Defense-in-Depth Validation Without Breaking Testability
Enforcing `$jsonSchema` inside MongoDB ensures malformed documents are rejected even if Python code is bypassed, yet mock libraries like `mongomock` do not implement MongoDB's `collMod` command.  
**Resolution:** I designed `AnimalShelterRepository.apply_schema_validation()` to apply `validationLevel="strict"` and `validationAction="error"` on live `mongod` servers while catching `NotImplementedError` gracefully for lightweight unit mocks, and verified real `WriteError` rejections directly in `tests/test_database.py` against the local MongoDB daemon.

### Challenge 4: Eliminating Client-Side Memory Bloat via `$facet` Pipelines
The original Dash dashboard executed `db.read({})` on startup and inside callbacks, pulling the entire dataset into Pandas before computing pie charts.  
**Resolution:** I engineered `get_dashboard_summary_facet()` using MongoDB's `$facet` stage so `mongod` computes breed counts, outcome breakdowns, and aggregate age statistics in a single server-side pass—delivering a **15.52x speedup** over client-side full-collection Pandas grouping and ensuring the UI scales cleanly as the shelter dataset grows.

---

## 5. References
* Abuimeish, M. (2026a). *CS 499 Module One assignment: ePortfolio enhancement plan*. Southern New Hampshire University. https://boombloom.github.io/cs499-eportfolio/
* Abuimeish, M. (2026b). *CS 340 Project Two: Grazioso Salvare dashboard* [Source code]. GitHub. https://github.com/BoomBloom/CS340-Grazioso-Salvare-Dashboard
* Kleppmann, M. (2017). *Designing data-intensive applications: The big ideas behind reliable, scalable, and maintainable systems*. O'Reilly Media.
* MongoDB, Inc. (2024). *MongoDB manual: Compound indexes, ESR rule, schema validation, and aggregation pipeline optimization*. https://www.mongodb.com/docs/manual/
* OWASP Foundation. (2021). *OWASP Top 10: Injection and broken access control*. https://owasp.org/www-project-top-ten/
* Southern New Hampshire University. (n.d.). *CS 499 Milestone Four guidelines and rubric: Enhancement three: Databases* [Course document]. Brightspace.
