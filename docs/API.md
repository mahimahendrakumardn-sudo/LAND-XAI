# API Documentation: LAND-XAI

This document outlines the RESTful endpoints for the backend Spring Boot application and the Python FastAPI ML/GIS service.

### Base URLs
- **Backend API**: `http://localhost:8080/api`
- **ML Service API**: `http://localhost:8000/api`

### Authentication
None for Phase 1 (planned for future phases).

### Response Format
All JSON responses follow a standardized wrapper envelope:
```json
{
  "success": true,
  "data": { ... },
  "message": "Operation completed successfully",
  "timestamp": "2026-09-28T12:00:00Z"
}
```

### Endpoints

#### 1. Health
- **GET /health** (Backend & ML Service)
  - *Description*: Check service availability.
  - *Parameters*: None
  - *Response Example*: `{"success": true, "data": {"status": "UP"}, "message": "Service is healthy", "timestamp": "..."}`
  - *Status*: 200 OK

#### 2. Study Areas
- **GET /study-areas**
  - *Description*: Retrieve list of configured study areas (e.g., Bengaluru Urban).
  - *Parameters*: None
  - *Status*: 200 OK
- **GET /study-areas/{id}**
  - *Description*: Retrieve geometry and metadata for a specific study area.
  - *Parameters*: `id` (Path)
  - *Status*: 200 OK

#### 3. Satellite Observations
- **GET /observations**
  - *Description*: List available satellite observations for a temporal range.
  - *Parameters*: `start_date`, `end_date`, `study_area_id` (Query)
  - *Status*: 200 OK
- **POST /observations/ingest**
  - *Description*: Trigger ingestion pipeline for a new observation.
  - *Parameters*: `{"source": "Sentinel-2", "date": "2026-09-28", "bbox": [...]}` (Body)
  - *Status*: 202 Accepted

#### 4. LULC (Land Use / Land Cover)
- **GET /lulc/layers**
  - *Description*: Retrieve available LULC classifications.
  - *Parameters*: `date` (Query)
  - *Status*: 200 OK
- **GET /lulc/stats**
  - *Description*: Retrieve area statistics for classes within a study area on a specific date.
  - *Parameters*: `date`, `study_area_id` (Query)
  - *Status*: 200 OK

#### 5. Change Events
- **GET /events**
  - *Description*: Query verified land transformation events.
  - *Parameters*: `start_date`, `end_date`, `type`, `min_confidence` (Query)
  - *Status*: 200 OK
- **GET /events/{id}**
  - *Description*: Get detailed trajectory and metadata for a specific event.
  - *Parameters*: `id` (Path)
  - *Status*: 200 OK

#### 6. Alerts
- **GET /alerts**
  - *Description*: Retrieve system-generated early warnings based on events.
  - *Parameters*: `status` (active/resolved) (Query)
  - *Status*: 200 OK
- **PUT /alerts/{id}/acknowledge**
  - *Description*: Mark an active alert as acknowledged.
  - *Parameters*: `id` (Path)
  - *Status*: 200 OK

#### 7. Dashboard
- **GET /dashboard/summary**
  - *Description*: Retrieve high-level metrics for dashboard initialization.
  - *Parameters*: `study_area_id` (Query)
  - *Status*: 200 OK

#### 8. Transitions
- **GET /transitions/matrix**
  - *Description*: Retrieve the transition matrix between two time periods.
  - *Parameters*: `start_date`, `end_date`, `study_area_id` (Query)
  - *Status*: 200 OK

#### 9. Risk
- **GET /risk/hotspots**
  - *Description*: Retrieve detected spatial hotspots for potential future transformation.
  - *Parameters*: `study_area_id` (Query)
  - *Status*: 200 OK

#### 10. AI Assistant
- **POST /assistant/query**
  - *Description*: Send a natural language query about the geospatial data.
  - *Parameters*: `{"query": "Where are the new built-up areas since 2023?"}` (Body)
  - *Status*: 200 OK

#### 11. ML Service Specific Endpoints
*(Base URL: http://localhost:8000/api)*
- **POST /ml/predict**
  - *Description*: Run inference on a specific observation data cube.
  - *Parameters*: `{"observation_id": 123, "model": "rf_v1"}` (Body)
  - *Status*: 202 Accepted
- **POST /ml/change-detection**
  - *Description*: Execute the temporal sequence analysis for a given time range.
  - *Parameters*: `{"start_date": "...", "end_date": "...", "bbox": [...]}` (Body)
  - *Status*: 202 Accepted

#### 12. Module 19: Multi-Temporal Alert & SMS Notification System
- **GET /alerts**
  - *Description*: Retrieve all multi-temporal transformation alerts with optional status/type filter.
  - *Parameters*: `alert_type` (Query, optional), `status` (Query, optional)
  - *Status*: 200 OK
- **GET /alerts/stats**
  - *Description*: Retrieve aggregated alert metrics by type, severity, and simulated SMS count.
  - *Status*: 200 OK
- **GET /alerts/{id}**
  - *Description*: Retrieve full alert record with temporal trajectory, confidence, and recipient details.
  - *Status*: 200 OK
- **GET /alerts/nearby**
  - *Description*: Query alerts within radius using the Haversine formula.
  - *Parameters*: `lat` (float), `lon` (float), `radius_km` (float, default 25.0)
  - *Status*: 200 OK
- **POST /alerts/test**
  - *Description*: Generate a safe test alert with nearest recipient matching and Mock SMS simulation.
  - *Parameters*: `{"alertType": "WATER_BODY_REDUCTION", "severity": "HIGH", "latitude": 12.9362, "longitude": 77.6741, "affectedArea": 1.85}` (Body)
  - *Status*: 200 OK
- **PUT /alerts/{id}/acknowledge**
  - *Description*: Operator acknowledges alert.
  - *Status*: 200 OK
- **PUT /alerts/{id}/resolve**
  - *Description*: Operator marks alert as resolved.
  - *Status*: 200 OK
- **POST /alerts/{id}/send**
  - *Description*: Re-dispatch SMS notification to the mapped recipient.
  - *Status*: 200 OK
- **GET /alert-recipients**
  - *Description*: Retrieve all registered authorized alert recipients.
  - *Parameters*: `active_only` (bool, default false)
  - *Status*: 200 OK
- **POST /alert-recipients**
  - *Description*: Register a new authorized recipient.
  - *Status*: 200 OK
- **GET /notifications**
  - *Description*: Audit log of all dispatched and simulated SMS notifications.
  - *Parameters*: `limit` (int, default 50)
  - *Status*: 200 OK

