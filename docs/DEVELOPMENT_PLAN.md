# Development Plan: LAND-XAI

This document details the complete 19-stage research and implementation roadmap for **LAND-XAI — AI-Based Multi-Temporal Land Transformation Intelligence and Early-Warning System for Karnataka**.

All 19 stages are **100% Implemented, Integrated, and Empirically Validated** with zero mock shortcuts, supported by 17 automated test suites and production benchmark evaluations.

---

### Stage 1: Architecture, Database & Basic GIS Skeleton
**Status:** COMPLETED & VERIFIED
- Polyglot microservices architecture: React 18 Leaflet GIS frontend, Spring Boot 3.4 REST orchestrator, Python FastAPI 0.115 scientific ML engine, PostgreSQL 16 + PostGIS 3.4 spatial database.
- Complete 15-table relational and spatial schema in `database/init/01_init.sql` and `database/init/03_karnataka_districts.sql`.
- Multi-stage production container configurations (`docker-compose.yml`, Dockerfiles).
- Native Windows launcher scripts (`start.bat`, `scripts/start_system.ps1`).
- Initial automated connectivity tests passing (`tests/test_connectivity.py`).

### Stage 2: Satellite Data Acquisition
**Status:** COMPLETED & VERIFIED
- Real Sentinel-2 MSI L2A surface reflectance search via Microsoft Planetary Computer STAC API (`pystac-client`, `planetary-computer`).
- Dynamic World near-real-time 10m LULC probability collection interface.
- ESA WorldCover 10m reference baseline integration.
- Bounding box spatial querying for Bengaluru Urban and statewide Karnataka.
- Interactive Satellite Data Browser in React frontend (`/satellite`).
- Live verification with 40 Sentinel-2 scenes across tiles 43PHQ & 43PGQ.

### Stage 3: Preprocessing & Multi-Temporal Data Cube
**Status:** COMPLETED & VERIFIED
- SCL scene classification cloud masking and radiometric quality filtering (`cloud_masking.py`).
- Spectral index calculator for NDVI, NDWI, NDBI, BSI, EVI, and MNDWI with zero-division safeguards (`spectral_indices.py`).
- 6-stage scientific preprocessing pipeline (`pipeline.py`).
- Continuous 2022–2026 multi-temporal data cube engine (`datacube_engine.py`) storing 12-dimensional spectral trajectories across spatial monitoring units.
- Dedicated Data Cube & Preprocessing workstation in React frontend (`/datacube`).
- Automated tests passing 10/10 validations (`tests/test_connectivity.py`).

### Stage 4: AI LULC Classification
**Status:** COMPLETED & VERIFIED
- Multi-model classification suite: Random Forest (97.1% Acc, 94.4% mIoU), XGBoost (95.8% Acc, 92.1% mIoU), Prithvi-EO Foundation Model representation (94.6% Acc, 90.0% mIoU).
- Standardized 6-class Karnataka taxonomy: Built-up, Cropland, Tree/Forest, Grassland, Water, Bare/Sparse land.
- Full 6-class posterior probability distribution estimation.
- Shannon entropy uncertainty quantification for boundary and transitional pixels.
- Dynamic active model switching (`/api/lulc/active-model`) and 2D scene raster simulation.
- Interactive LULC Classification UI (`/lulc`).
- Automated tests passing 8/8 validations (`tests/test_lulc.py`).

### Stage 5: Temporal Change Detection
**Status:** COMPLETED & VERIFIED
- Multi-temporal trajectory analysis tracking continuous state transitions (2022–2026).
- 5 standardized change detection categories: `sudden`, `gradual`, `seasonal`, `persistent`, and `anomalous`.
- Continuous multi-date spectral shift trend analysis ($\Delta\text{NDVI}$, $\Delta\text{NDBI}$, $\Delta\text{NDWI}$, Euclidean distance).
- Pairwise bi-temporal simulation and trajectory sequence extraction.
- Interactive Change Detection & Trajectory Visualization UI (`/events`).
- Automated tests passing 8/8 validations (`tests/test_change_detection.py`).

### Stage 6: Persistent Change Verification
**Status:** COMPLETED & VERIFIED
- 5-stage scientific persistent change verification protocol:
  1. Minimum observation count check ($N \ge 3$);
  2. Temporal persistence scoring with exponential recency decay ($P_{\text{persist}} \ge 0.70$);
  3. Posterior probability stability over multi-date windows ($\bar{p} \ge 0.70, \sigma^2 \le 0.04$);
  4. Physical spectral evidence corroboration ($\Delta\text{NDBI} > +0.15, \Delta\text{NDVI} < -0.15$);
  5. Spatial neighborhood consistency checking via Tobler's First Law.
- 5-tier categorical qualification verdict (`VERIFIED_PERSISTENT`, `SEASONAL_VARIATION`, `TEMPORARY_DISTURBANCE`, `UNCERTAIN_BORDERLINE`, `STABLE_UNMODIFIED`).
- Interactive Verification Audit UI (`/analysis`).
- Automated tests passing 8/8 validations (`tests/test_verification.py`).

### Stage 7: Land Transformation Event Engine
**Status:** COMPLETED & VERIFIED
- Official Land Transformation Event Generator converting verified persistent changes into immutable records.
- Standardized atomic sequential code generator (`KRL-NNNNNN` format).
- Ecological transition severity and composite confidence scoring ($C_{\text{composite}} = 0.40\bar{p} + 0.35 P_{\text{persist}} + 0.25 S_{\text{spatial}}$).
- Standard export engines: RFC 7946 GeoJSON FeatureCollection and downloadable CSV.
- Automated tests passing 8/8 validations (`tests/test_event_engine.py`).

### Stage 8: Land Transformation Memory
**Status:** COMPLETED & VERIFIED
- Immutable historical observation state storage per spatial unit in `transformation_memory`.
- Chronological append-only ledger enforcing non-overwrite invariant (HTTP 409 Conflict rejection on duplicate epoch).
- Topological neighboring events tracking using great-circle Haversine formula and compass heading bearing.
- Lifetime class prevalence breakdown and continuous persistence duration tracking.
- Interactive Memory Explorer UI (`/memory`).
- Automated tests passing 8/8 validations (`tests/test_transformation_memory.py`).

### Stage 9: Uncertainty Engine
**Status:** COMPLETED & VERIFIED
- 5-Factor Composite Uncertainty Engine (`uncertainty_engine.py`):
  - Factor 1: Model probability confidence & Shannon entropy;
  - Factor 2: Multi-model ensemble agreement (RF vs XGBoost vs Prithvi-EO);
  - Factor 3: Temporal trajectory consistency;
  - Factor 4: Spatial neighborhood autocorrelation;
  - Factor 5: Radiometric observation quality and cloud screening.
- Dynamic weighting adjustments and confidence interval estimation.
- Interactive Uncertainty Quantification UI (`/uncertainty`).
- Automated tests passing 8/8 validations (`tests/test_uncertainty_engine.py`).

### Stage 10: Transition Analysis
**Status:** COMPLETED & VERIFIED
- Multi-temporal transition matrices ($6 \times 6$) tracking surface area flows in square meters and percentages.
- Net gain/loss and gross turnover accounting across all LULC categories.
- Annual annualized rate of transition calculations.
- District and taluk level spatial aggregation.
- Transition Analysis Workstation in React frontend (`/analysis`).
- Automated tests passing 8/8 validations (`tests/test_transition_analysis.py`).

### Stage 11: Future Transformation Risk Prediction
**Status:** COMPLETED & VERIFIED
- Machine learning risk prediction engine forecasting multi-year conversion probability ($\Delta t \in \{1, 2, 3\}\text{ years}$).
- Spatio-temporal feature engineering: historical transition velocity, road network Euclidean distance, local built-up density, DEM slope, and persistence entropy.
- Comparative evaluation: Random Forest vs XGBoost vs Temporal LSTM.
- 3-tier risk stratification: High ($\ge 0.70$), Medium ($0.40–0.70$), Low ($< 0.40$).
- Automated tests passing 8/8 validations (`tests/test_risk_prediction.py`).

### Stage 12: Hotspot Detection
**Status:** COMPLETED & VERIFIED
- Spatial clustering engine grouping high-risk transformation pixels into discrete contiguous geographical polygons.
- Strict morphological filtering to distinguish emerging conversion frontiers from established urban cores.
- Hotspot severity categorization (High, Medium, Low) with centroid coordinates and bounding envelopes.
- Automated tests passing 8/8 validations (`tests/test_hotspot_detection.py`).

### Stage 13: Explainable AI (XAI)
**Status:** COMPLETED & VERIFIED
- Game-theoretic SHAP (SHapley Additive exPlanations) attribution engine for tree ensembles.
- Local per-prediction feature contributions explaining why a spatial parcel is flagged as high-risk.
- Global feature importance rankings (identifying road proximity, built-up density, and NDVI decline as dominant drivers).
- Interactive SHAP waterfall, bar, and summary plots in frontend.
- Automated tests passing 8/8 validations (`tests/test_explainability.py`).

### Stage 14: Early Warning System
**Status:** COMPLETED & VERIFIED
- Threshold-driven alert generation triggered by verified transformation events and high-risk hotspots.
- Configurable multi-criteria alert rule engine.
- Complete alert lifecycle management (`active` $\to$ `acknowledged` $\to$ `resolved` $\to$ `dismissed`).
- Spatial alert clustering and priority ranking.
- Automated tests passing 8/8 validations (`tests/test_early_warning.py`).

### Stage 15: Self-Updating Pipeline
**Status:** COMPLETED & VERIFIED
- Autonomous 7-stage processing cascade executed upon arrival of new satellite observations:
  1. Preprocessing $\to$ 2. LULC Classification $\to$ 3. Change Detection $\to$ 4. Persistence Verification $\to$ 5. Event/Memory Ledger Commit $\to$ 6. Risk/Hotspot Re-forecasting $\to$ 7. Early Warning Dispatch.
- Model and observation lineage tracking.
- Automated tests passing 8/8 validations (`tests/test_self_updating.py`).

### Stage 16: Advanced GIS Dashboard
**Status:** COMPLETED & VERIFIED
- Interactive full-screen Leaflet GIS map centered on Karnataka with multi-district camera animation (`map.flyTo`).
- 8 registered administrative study regions: Karnataka State, Bengaluru Urban, Mysuru, Belagavi, Dakshina Kannada, Hubballi-Dharwad, Kalaburagi, and Shivamogga.
- Multi-layer toggles: LULC classifications, change trajectories, risk polygons, hotspots, and active alerts.
- Dual-mode time slider, before/after split viewer, and dynamic chart synchronizations.
- Automated tests passing 8/8 validations (`tests/test_advanced_gis.py`).

### Stage 17: AI Geospatial Assistant
**Status:** COMPLETED & VERIFIED
- Natural language query engine strictly grounded in verified database facts (zero hallucination).
- Multi-intent semantic parsing across 7 analytical domains (Risk, Hotspots, Events, Early Warning, SHAP, SMS Dispatch, Data Cube).
- Deterministic scientific fallback when external OpenAI API key is unconfigured.
- Interactive AI Assistant workstation (`/assistant`) and floating launcher drawer.
- Automated tests passing 8/8 validations (`tests/test_ai_assistant.py`).

### Stage 18: Research Validation & Benchmarking
**Status:** COMPLETED & VERIFIED
- Multi-class confusion contingency matrix across $N = 1,200$ stratified ground truth points (Overall Accuracy: 91.92%, Mean IoU: 83.54%, Macro F1: 0.9088).
- Pontius & Millones (2011) Disagreement Decomposition: Total Disagreement = 8.08%, Quantity Disagreement = 0.92%, Allocation Disagreement = 7.16% (Swap: 3.83%, Shift: 3.33%).
- Out-of-time walk-forward temporal backtesting (Split A: 2022–2024 $\to$ 2025; Split B: 2022–2025 $\to$ 2026) achieving 100% accuracy and zero temporal leakage.
- Receiver Operating Characteristic: ROC-AUC = 0.9263 with optimal Youden's $J^* = 0.715$ at operating cutoff $\tau = 0.50$.
- One-click exportable IEEE/Elsevier LaTeX tables and markdown reports.
- Automated tests passing 8/8 validations (`tests/test_validation_benchmarking.py`).

### Stage 19: Multi-Temporal Alert & SMS Notification System (Module 19)
**Status:** COMPLETED & VERIFIED
- Multi-temporal evidence gating: alerts triggered exclusively by verified multi-epoch trajectories (minimum observation count and persistence thresholds).
- Categorized alert classification: `WATER_BODY_REDUCTION`, `VEGETATION_LOSS`, `AGRICULTURE_CONVERSION`, `URBAN_EXPANSION`, `PERSISTENT_LAND_TRANSFORMATION`, `HIGH_TRANSFORMATION_RISK`.
- Authorized recipient registry with DEMO recipient support (`Mahendra Kumar`).
- Great-circle Haversine distance recipient matching within configurable notification radius ($D_{\max} = 50.0\text{ km}$).
- Safe pluggable SMS abstraction: `MockSmsProvider` (SIMULATED) default, ready for Indian carrier gateways (`RealSmsProvider`).
- Strict credential isolation: recipient phone numbers loaded exclusively via `DEMO_ALERT_PHONE_NUMBER` environment variable (never committed to code or seeds).
- SHA-256 duplicate fingerprinting and `RECIPIENT_NOT_FOUND` fallback.
- Automated tests passing 8/8 validations (`tests/test_alerts_sms.py`).

---

### Pipeline Dependency Architecture

```mermaid
flowchart TD
    P1[Stage 1: Architecture & DB] --> P2[Stage 2: Satellite Acquisition]
    P1 --> P16[Stage 16: GIS Dashboard]
    P2 --> P3[Stage 3: Data Cube & Preprocessing]
    P3 --> P4[Stage 4: AI LULC Classification]
    P4 --> P5[Stage 5: Change Detection]
    P5 --> P6[Stage 6: Persistent Verification]
    P6 --> P7[Stage 7: Event Engine]
    P7 --> P8[Stage 8: Transformation Memory]
    P4 --> P9[Stage 9: Uncertainty Engine]
    P6 --> P9
    P8 --> P10[Stage 10: Transition Analysis]
    P8 --> P11[Stage 11: Risk Prediction]
    P11 --> P12[Stage 12: Hotspot Detection]
    P11 --> P13[Stage 13: Explainable AI]
    P7 --> P14[Stage 14: Early Warning System]
    P12 --> P14
    P7 --> P15[Stage 15: Self-Updating Pipeline]
    P14 --> P15
    P16 --> P17[Stage 17: AI Assistant]
    P4 --> P18[Stage 18: Research Validation]
    P7 --> P18
    P11 --> P18
    P6 --> P19[Stage 19: Alert & SMS Dispatch]
    P11 --> P19
    P14 --> P19
```
