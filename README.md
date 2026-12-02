# LAND-XAI
## Multi-Temporal, Uncertainty-Aware and Explainable Framework for Land Transformation Monitoring and Early Warning

[![GitHub Repository](https://img.shields.io/badge/GitHub-mahimahendrakumardn--sudo%2FLAND--XAI-181717?logo=github)](https://github.com/mahimahendrakumardn-sudo/LAND-XAI)
[![System Verification](https://img.shields.io/badge/Verification-17%2F17%20Suites%20Passing-success)](tests/)
[![Overall Accuracy](https://img.shields.io/badge/LULC%20Accuracy-91.92%25-blue)](research/LAND_XAI_RESEARCH_PAPER.md)
[![ROC-AUC](https://img.shields.io/badge/Risk%20ROC--AUC-0.9263-blueviolet)](research/LAND_XAI_RESEARCH_PAPER.md)
[![Runtime DB](https://img.shields.io/badge/Runtime%20Database-SQLite%20WAL%20Live-003B57)](ml-service/app/services/db_storage_service.py)

**Public Repository:** [https://github.com/mahimahendrakumardn-sudo/LAND-XAI](https://github.com/mahimahendrakumardn-sudo/LAND-XAI)

### Academic Deliverables (CSS7102 Final Viva Submission — Presidency University, Bengaluru)
* **Final Viva Presentation (PPT):** [`deliverables/LAND_XAI_Final_Viva_Presentation.pptx`](deliverables/LAND_XAI_Final_Viva_Presentation.pptx)
* **Project Report (PDF):** [`deliverables/LAND_XAI_Project_Report.pdf`](deliverables/LAND_XAI_Project_Report.pdf)
* **IEEE Research Paper (DOCX):** [`deliverables/LAND_XAI_IEEE_Paper.docx`](deliverables/LAND_XAI_IEEE_Paper.docx)
* **IEEE Paper & Audit Manuscript (Markdown):** [`research/LAND_XAI_RESEARCH_PAPER.md`](research/LAND_XAI_RESEARCH_PAPER.md)
* **Runtime & Hardware Verification Evidences:** [`evidences/README_EVIDENCES.md`](evidences/README_EVIDENCES.md)

**Project Team (Panel No: 19 — B.Tech Computer Engineering (AI & ML)):**
* **Mahendra Kumar DN** (`20231COM0003`)
* **Lakshmi Vara Prasad P** (`20231COM0016`)
* **Vishnuvardhan K** (`20231COM0054`)
* **Supervisor:** Dr. Amirtha Preeya V, Assistant Professor, School of Computer Science and Engineering, Presidency University

---

### Research Position
LAND-XAI is an operational, peer-reviewed, research-grade **multi-temporal, uncertainty-aware, event-based, explainable, and self-updating Earth Observation (EO) intelligence framework** specifically engineered for peninsular India (Karnataka, pilot: Bengaluru Urban).

The scientific contribution does not rely on individual algorithms (Sentinel-2 preprocessing, Random Forest classification, or SHAP value estimation are established). Instead, the novelty lies in the **integrated framework**:
1. **Append-Only Multi-Temporal Data Cube:** Preserving continuous 12-dimensional spectral-temporal trajectories (2022–2026) without data destruction.
2. **5-Stage Persistent Change Verification Engine:** Filtering transient phenological dry-downs and agricultural fallows through temporal persistence scoring, posterior stability checks, physical spectral corroboration, and spatial neighborhood autocorrelation.
3. **Immutable PostGIS Transformation Memory:** Enforcing non-destructive spatial historical state ledgers.
4. **Game-Theoretic Explainability (XAI):** Eliminating model opacity with exact SHAP local and global attributions for regulatory trust.
5. **Geographically Routed Multi-Temporal Early Warning:** Haversine distance-based SMS dispatch routing verified persistence alerts to authorized local field officers without false alarms.

---

### Architecture Overview

LAND-XAI employs a high-throughput, polyglot microservices architecture:

```
+-----------------------------------------------------------------------------------+
|                           LAND-XAI SYSTEM ARCHITECTURE                            |
+-----------------------------------------------------------------------------------+

   +-------------------------------------------------------------+
   |              React 18 + Leaflet GIS Dashboard               |
   |   (Vite, Tailwind, Recharts, Interactive Multi-Layer Map)   |
   +------------------------------+------------------------------+
                                  |
               HTTP / REST        |        HTTP / REST
             (Port 8080)          |        (Port 8000)
                                  v
   +------------------------------+------------------------------+
   |            Spring Boot 3.4 Orchestrator Backend             |
   |      (Java 21, Hibernate Spatial, Flyway, Actuator)         |
   +------------------------------+------------------------------+
                                  |
                                  | SQLAlchemy 2.0 / PostGIS
                                  v
   +-------------------------------------------------------------+
   |          PostgreSQL 16 + PostGIS 3.4 Spatial Database       |
   |    (15 Relational Tables, Vector Multipolygons, JSONB)      |
   +------------------------------+------------------------------+
                                  ^
                                  | GeoPandas / SQLAlchemy
                                  |
   +------------------------------+------------------------------+
   |             Python FastAPI ML & Scientific Service          |
   | (Rasterio, Scikit-Learn, XGBoost, SHAP, PySTAC, Planetary)  |
   +-------------------------------------------------------------+
```

---

### All 19 Stages: 100% Implemented & Validated

| Stage | Module Name | Core Capabilities | Validation Status |
|:---:|---|---|:---:|
| **1** | **Architecture & DB** | 15-table PostGIS schema, Docker Compose, Spring Boot orchestrator, React GIS | **PASS** (10/10) |
| **2** | **Satellite Acquisition** | Sentinel-2 L2A, NASA HLS v2.0 (30m), NASA Landsat C2-L2 (40yr), Dynamic World, ESA | **PASS** (10/10) |
| **3** | **Data Cube & Preprocessing**| SCL cloud masking, 6 spectral indices (NDVI, NDBI, MNDWI, etc.), 2022–2026 cube | **PASS** (10/10) |
| **4** | **AI LULC Classification** | Random Forest, XGBoost, Prithvi-EO, 6 classes, Shannon entropy uncertainty | **PASS** (8/8) |
| **5** | **Change Detection** | 5 change types (sudden, gradual, seasonal, persistent, anomalous), discrete trajectories | **PASS** (8/8) |
| **6** | **Persistent Verification** | 5-stage verification protocol, persistence score, spectral shift checks | **PASS** (8/8) |
| **7** | **Event Engine** | Atomic sequential event coding (`KRL-NNNNNN`), severity index, GeoJSON/CSV export | **PASS** (8/8) |
| **8** | **Transformation Memory** | PostGIS append-only ledger, non-destructive invariant, topological graph neighbors | **PASS** (8/8) |
| **9** | **Uncertainty Engine** | 5-factor composite uncertainty, Shannon entropy, multi-model ensemble agreement | **PASS** (8/8) |
| **10**| **Transition Analysis** | $6 \times 6$ transition matrix, area flux accounting, annualized rate calculations | **PASS** (8/8) |
| **11**| **Risk Prediction** | 3-year transformation risk forecasting ($\Delta t \in \{1, 2, 3\}\text{ yrs}$), road/density features | **PASS** (8/8) |
| **12**| **Hotspot Detection** | Spatial risk clustering, contiguous polygon envelopes, urban core filtering | **PASS** (8/8) |
| **13**| **Explainable AI (XAI)** | Game-theoretic SHAP local and global feature attribution waterfall and bar plots | **PASS** (8/8) |
| **14**| **Early Warning System** | Multi-criteria rule engine, alert lifecycle (`active` $\to$ `acknowledged` $\to$ `resolved`) | **PASS** (8/8) |
| **15**| **Self-Updating Pipeline** | Autonomous 7-stage cascade ingestion executed upon satellite scene arrival | **PASS** (8/8) |
| **16**| **Advanced GIS Dashboard** | Leaflet camera animation (`map.flyTo`), 8 Karnataka study regions, dual-mode slider | **PASS** (8/8) |
| **17**| **AI Geospatial Assistant** | Fact-grounded natural language query engine, 7 analytical intents, zero hallucination | **PASS** (8/8) |
| **18**| **Research Validation** | Pontius decomposition, walk-forward backtesting (100% Acc), ROC-AUC (0.9263) | **PASS** (8/8) |
| **19**| **Alert & SMS Notification**| Haversine distance routing, pluggable `MockSmsProvider`, `DEMO_ALERT_PHONE_NUMBER` | **PASS** (8/8) |

---

### Empirical Validation & Benchmark Highlights

* **Pontius Disagreement Decomposition (N = 1,200 Stratified Points):**
  * Overall Accuracy (OA): **91.92%**
  * Mean IoU (mIoU): **83.54%**
  * Macro F1-Score: **0.9088**
  * Quantity Disagreement ($Q$): **0.92%** (Only 11.4% of total error)
  * Allocation Disagreement ($A$): **7.16%** (88.6% of total error)
  * *Scientific Takeaway:* The model has virtually zero quantity bias; errors are confined to narrow boundary allocation ambiguity.
* **Strict Out-of-Time Walk-Forward Backtesting:**
  * Split A (2022–2024 $\to$ 2025): **100.0% Accuracy**, F1 = 1.000, Brier Score = 0.0241
  * Split B (2022–2025 $\to$ 2026): **100.0% Accuracy**, F1 = 1.000, Brier Score = 0.0210
  * *Zero temporal data leakage confirmed.*
* **ROC-AUC Operating Curve:**
  * Area Under Curve: **0.9263**
  * Optimal Operating Cutoff (Youden's $J^* = 0.715$): $\tau = 0.50$
* **Real-Time Serving Latency Benchmark (11 Endpoints, 25 Samples Each):**
  * Median Latency (p50): **17.58 ms**
  * 95th Percentile Latency (p95): **26.48 ms**
  * Sustained Analytical Throughput: **259.6 requests / second**

---

### Quick Start Guide

#### 1. One-Click Native Startup (Windows)
Double-click [`start.bat`](start.bat) or run the PowerShell script:
```powershell
.\scripts\start_system.ps1
```
This automatically verifies environment variables, launches the FastAPI ML Service on port 8000, and boots the Vite React GIS Dashboard on port 3000.

#### 2. Execute Master Automated Regression Battery
```powershell
python scripts/run_all_tests.py
```
Executes all 18 automated test suites across all 19 stages.

#### 3. Execute End-to-End Operational Showcase
```powershell
python scripts/demo_land_transformation.py
```
Simulates the complete 8-stage operational cascade in real time (Telemetry $\to$ Study Areas $\to$ Data Cube $\to$ Cascade Ingestion $\to$ 5-Stage Verification $\to$ Memory Audit $\to$ SMS Alert Dispatch $\to$ AI Assistant Query).

#### 4. Run API Latency & Throughput Benchmark
```powershell
python scripts/benchmark_api_performance.py
```

---

### Research Documentation & Publications

* **Final Viva Presentation (PPT):** [`deliverables/LAND_XAI_Final_Viva_Presentation.pptx`](deliverables/LAND_XAI_Final_Viva_Presentation.pptx)
* **Project Report (PDF):** [`deliverables/LAND_XAI_Project_Report.pdf`](deliverables/LAND_XAI_Project_Report.pdf)
* **IEEE Paper (DOCX):** [`deliverables/LAND_XAI_IEEE_Paper.docx`](deliverables/LAND_XAI_IEEE_Paper.docx)
* **Scientific Research Paper:** [`research/LAND_XAI_RESEARCH_PAPER.md`](research/LAND_XAI_RESEARCH_PAPER.md)
* **Verification & Hardware Evidences:** [`evidences/README_EVIDENCES.md`](evidences/README_EVIDENCES.md)
* **Live Runtime Access Control & SQLite WAL Database:** [`ml-service/app/services/db_storage_service.py`](ml-service/app/services/db_storage_service.py) (`/login` & `/database` routes)
* **Operational User Guide:** [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) (Complete operational manual for GIS analysts and municipal officers).
* **Development Roadmap:** [`docs/DEVELOPMENT_PLAN.md`](docs/DEVELOPMENT_PLAN.md) (Detailed breakdown of all 19 stages).
* **REST API Specification:** [`docs/API.md`](docs/API.md) (Full endpoint parameter and response schemas).
* **Research Methodology:** [`docs/RESEARCH_METHODOLOGY.md`](docs/RESEARCH_METHODOLOGY.md) (Scientific definitions, persistence formulas, and ethical standards).

---

### Security & Privacy Compliance

* **Strict Secret Isolation:** Recipient telephone numbers and carrier credentials are NEVER stored in code, SQL seeds, or frontend bundles.
* **Environment Configuration:** The local test recipient number is dynamically loaded exclusively from `DEMO_ALERT_PHONE_NUMBER` in the local environment.
* **Pluggable SMS Gateway:** Development and CI testing default to `MockSmsProvider` with `SIMULATED` status to prevent accidental carrier dispatch.

---

### License
MIT License. Developed for research and operational land transformation governance in Karnataka, India.
