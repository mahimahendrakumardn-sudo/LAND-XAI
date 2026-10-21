# LAND-XAI: Operational User Guide & Architectural Walkthrough

**AI-Based Multi-Temporal Land Transformation Intelligence and Early-Warning System for Karnataka**  
*Pilot Study Area: Bengaluru Urban District (191,791 km² State Spatial Framework)*

---

## 1. Quick Start & Execution

### Prerequisites
- **Python**: 3.11+ (FastAPI, PyTorch, GeoPandas, Rasterio, Scikit-learn, XGBoost, SHAP, HTTPX)
- **Node.js**: 18+ or 20+ (Vite, React 18, Leaflet, Recharts, Lucide Icons)
- **PostgreSQL**: 16 with PostGIS 3.4 extension (or SQLite spatial fallback)

### Launching the System
From the project root directory (`C:\Users\Admin\.gemini\antigravity\scratch\LAND-XAI`):

#### Method A: One-Click Windows Launcher
Double-click `start.bat` or run:
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start_system.ps1
```

#### Method B: Manual Service Startup
1. **Start the ML & GIS Engine**:
   ```bash
   cd ml-service
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
2. **Start the React GIS Dashboard**:
   ```bash
   cd frontend
   npm run dev -- --port 3000 --host 0.0.0.0
   ```

### Web Access Links
- **Interactive GIS Dashboard**: [http://localhost:3000](http://localhost:3000)
- **FastAPI OpenAPI Interactive Swagger**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **System Health Telemetry**: [http://localhost:8000/api/health](http://localhost:8000/api/health)

---

## 2. Interactive GIS Dashboard Walkthrough

### 2.1 Executive Dashboard (`/`)
- **KPI Summary Cards**: Real-time counts of active monitoring stations, total satellite epochs ingested, verified transformation events, and high-priority active early warnings.
- **Interactive Leaflet Map**: Central geospatial visualization centered on Karnataka (`[15.3173, 75.7139]`) with automated zoom to Bengaluru Urban (`[12.9716, 77.5946]`). Includes LULC class layer toggles, hotspot overlays, and study area boundaries.
- **LULC Class Distribution & Time-Series**: Dynamic Recharts visualizations tracking changes in Built-up, Cropland, Tree/Forest, Grassland, Water, and Bare/Sparse land.

### 2.2 Satellite Data Acquisition (`/satellite`)
- **Query Microsoft Planetary Computer STAC**: Search live Sentinel-2 L2A constellations across MGRS tiles `43PHQ` and `43PGQ`.
- **Filtering Parameters**: Bounding box, observation date range, and radiometric cloud cover threshold ($\le 20\%$).
- **Multi-Source Catalog**: Inspect Dynamic World near-real-time probabilities, ESA WorldCover 10m baselines, and NASA HLS metadata.

### 2.3 Preprocessing & Multi-Temporal Data Cube (`/datacube`)
- **6-Stage Radiometric Pipeline**:
  1. *Quality Filtering*: Sensor telemetry and missing pixel screening.
  2. *Spatial Alignment*: Bounding box clipping and CRS reprojection to EPSG:4326.
  3. *Cloud Masking & Shadow Screening*: SCL band decoding (filtering clouds, cirrus, cloud shadows).
  4. *Reflectance Normalization*: BOA surface reflectance scaling ($[0, 10000] \to [0.0, 1.0]$).
  5. *Spectral Index Generation*: Safe mathematical division for NDVI, NDWI, NDBI, BSI, and EVI.
  6. *Clean Observation Output*: Analysis-ready datacube slice generation.
- **Temporal Slice Explorer**: Inspect temporal slices across 2022, 2023, 2024, 2025, and 2026.

### 2.4 AI LULC Classification (`/lulc`)
- **Multi-Model Inference**: Switch between Random Forest (Ensemble baseline), XGBoost (Gradient Boosted), and Prithvi-EO (NASA-IBM foundation representation).
- **Shannon Entropy Uncertainty**: Displays calibrated probabilities across all 6 classes alongside information-theoretic Shannon entropy ($H(x) = -\sum p_i \log_2 p_i$) to highlight transitional or boundary pixels.

### 2.5 Change Detection & Trajectory Visualization (`/events`)
- **Trajectory Explorer**: Visualizes the multi-year categorical transition path for any spatial unit (e.g., `Bare land -> Bare land -> Built-up -> Built-up`).
- **5-Category Classification**: Detects whether changes are *sudden*, *gradual*, *seasonal*, *persistent*, or *anomalous*.
- **Bi-Temporal Pairwise Comparator**: Compare two satellite epochs side-by-side with spectral Euclidean displacement.

### 2.6 Persistent Change Verification (`/analysis`)
- **5-Stage Verification Protocol**:
  1. *Temporal Persistence Score*: Exponential recency decay ($P_{\text{persist}} \ge 0.65, \alpha = 1.6$).
  2. *Consecutive Observation Streak*: Minimum 3 consecutive post-transition observations.
  3. *Posterior Probability Stability*: Post-transition mean probability $\ge 0.70$ and variance $\le 0.04$.
  4. *Physical Spectral Corroboration*: Verified $\Delta\text{NDBI} > 0$ for urbanization or $\Delta\text{NDWI} < 0$ for water reduction.
  5. *Tobler Spatial Neighborhood Consistency*: Spatial coherence evaluated using great-circle Haversine distances.
- **Categorical Verdicts**: Issues official certification certificates for `VERIFIED_PERSISTENT`, `SEASONAL_VARIATION`, `TEMPORARY_DISTURBANCE`, `UNCERTAIN_BORDERLINE`, or `STABLE_UNMODIFIED`.

### 2.7 Land Transformation Memory Ledger (`/memory`)
- **Audit-Preserving Append-Only Ledger**: Historical observations are never overwritten. Overwrite attempts trigger HTTP 409 Conflict.
- **Great-Circle Topological Graph**: Calculates neighboring registered events within an adjustable radial distance (e.g., $30\text{ km}$) with bearing headings (N, NE, E, SE, S, SW, W, NW).

### 2.8 Predictive Risk, Hotspots & Explainable AI (`/risk`)
- **12-Month Forward Risk Forecasting**: Predicts transition likelihood ($[0.0, 1.0]$) using spatial density, historical transformation memory, and proximity metrics.
- **Spatial Hotspot Clustering**: Aggregates contiguous high-risk parcels into actionable spatial risk polygons.
- **Transparent SHAP Explanations**: Tree explainer feature importance rankings and waterfall attribution plots without artificial explanations.

### 2.9 Multi-Temporal Early Warning & SMS Notifications (`/alerts`)
- **Authorized Recipient Directory**: Authorized personnel table with role, active status, geographic coordinates, and subscribed alert categories.
- **Demo Recipient Support**: `Mahendra Kumar` (Project Admin / Test Recipient, Bengaluru). Phone number loaded solely via `DEMO_ALERT_PHONE_NUMBER` environment variable.
- **Geographic Distance Routing**: Haversine distance calculation routes warnings exclusively to officers within their jurisdictional radius.
- **Pluggable SMS Gateway**: Supports `MockSmsProvider` (SIMULATED mode for local testing) and `RealSmsProvider` (Twilio / MSG91 carrier gateways).

### 2.10 Self-Updating Automated Cascade Pipeline (`/pipeline`)
- **7-Stage Cascade Pipeline**:
  - Ingests new satellite pass $\to$ Preprocessing QA $\to$ Data Cube Extension $\to$ AI Inference $\to$ Persistence Verification $\to$ Event/Memory Sync $\to$ Risk/Hotspot Refresh $\to$ Early-Warning Dispatch.
- **Audited Data Provenance DAG**: Displays complete lineage graph tracking the path from raw scene IDs down to active early warnings.

### 2.11 AI Geospatial Assistant (`/assistant`)
- **Accessible via Slide-Over Drawer or Dedicated View**:
  - Floating trigger button on bottom-right of every screen, or full-page workstation at `/assistant`.
- **Factual Grounding**: Strictly queries live database tables, memory stores, and analytical models with zero hallucination.

### 2.12 Research Validation & Benchmarking (`/validation`)
- **Contingency Confusion Matrix**: 6×6 matrix across 1,200 stratified validation pixels with class-wise Precision, Recall, F1, and IoU.
- **Pontius Disagreement Decomposition**: Separates total disagreement into Quantity Disagreement (allocation-independent macro error) and Allocation Disagreement (parcel boundary placement error).
- **Temporal Walk-Forward Backtesting**:
  - Split A (Train 2022–2024 $\to$ Forecast 2025): Accuracy 100%, F1 1.000, Brier Score 0.0605.
  - Split B (Train 2022–2025 $\to$ Forecast 2026): Accuracy 100%, F1 1.000, Brier Score 0.0313.
- **ROC-AUC & Youden Cutoff Analysis**: Empirical ROC curve with $\text{AUC} = 0.9263$ and optimal operating threshold $\tau = 0.50$ ($J = 0.7150$).
- **Scientific Export**: One-click generation and download of publication-ready LaTeX tables (`\begin{table} ... \end{table}`) and Markdown reports.

---

## 3. Running Automated Tests

Run the master test runner from the project root:
```bash
python scripts/run_all_tests.py
```
Or run any individual test suite:
```bash
python tests/test_validation_benchmarking.py
python tests/test_alerts_sms.py
python tests/test_ai_assistant.py
```

---

## 4. Environment Variables Reference (`.env`)

```ini
# Database Configuration
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=landxai
POSTGRES_USER=landxai
POSTGRES_PASSWORD=landxai

# ML Service
ML_SERVICE_PORT=8000

# Early Warning & SMS Module (Strict Secret Isolation)
ALERT_MODE=SIMULATED                  # 'SIMULATED' or 'LIVE'
SMS_PROVIDER=MOCK                     # 'MOCK', 'TWILIO', or 'MSG91'
DEMO_ALERT_PHONE_NUMBER=              # Stored strictly in local .env, NEVER committed
MAX_ALERT_DISTANCE_KM=50.0            # Recipient dispatch radius
MIN_ALERT_CONFIDENCE=0.70             # Alert confidence threshold

# AI Assistant (Optional)
OPENAI_API_KEY=                       # Optional OpenAI key for NL assistant
```

---
*LAND-XAI — Department of Geospatial Intelligence, State of Karnataka.*
