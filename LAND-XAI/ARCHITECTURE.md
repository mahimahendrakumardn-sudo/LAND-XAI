# LAND-XAI System Architecture

## Overview
LAND-XAI is an AI-based multi-temporal land transformation intelligence and early-warning framework for Karnataka, India.

```
+-----------------------------------------------------------------------------------+
|                                  USER INTERFACE                                   |
|                      React 18 + Leaflet GIS + Recharts (:3000)                    |
|  - Dashboard      - Satellite Browser    - Data Cube Explorer   - Alert & SMS GIS |
+------------------------------------------+----------------------------------------+
                                           | HTTP / Proxy
                                           v
+-----------------------------------------------------------------------------------+
|                               BACKEND SERVICES                                    |
|                                                                                   |
|  Spring Boot REST API (:8080)             Python FastAPI ML/GIS Service (:8000)   |
|  - JPA / Hibernate Entities               - Satellite Data Acquisition (STAC)     |
|  - Relational Mapping & Auth              - SCL Cloud Masking & Normalization     |
|  - Notification Orchestration             - Multi-Temporal Data Cube (2022-2026)  |
|                                           - Module 19: Alert Engine & Routing     |
|                                           - Pluggable SMS Provider (Mock/Real)    |
+------------------------------------------+----------------------------------------+
                                           | Database Sessions
                                           v
+-----------------------------------------------------------------------------------+
|                         PERSISTENCE & SPATIAL ENGINE                              |
|                       PostgreSQL 16 + PostGIS 3.4 (:5432)                         |
|  - 15 Core Tables (Study Areas, Observations, Predictions, Changes, Risk)         |
|  - Module 19 Tables: alert_recipients, alert_recipients_map, sms_notifications    |
+-----------------------------------------------------------------------------------+
```

## Module 19: Multi-Temporal Alert & SMS Notification System

### Operational Sequence:
1. **Multi-Temporal Detection**: Observation sequence (2022–2026) verified across data cube.
2. **Persistence Evidence Evaluation**:
   - Evaluates multi-temporal persistence count (e.g. >= 2 subsequent years of reduced water or built-up expansion).
   - Validates confidence threshold (>= 0.70).
3. **Duplicate Prevention**:
   - Computes deterministic SHA-256 fingerprint:
     `fingerprint = sha256(alert_type:lat:lon:start_date:end_date)`
   - Avoids repetitive notifications for known persistent events.
4. **Geographic Recipient Routing**:
   - Queries active recipients registered in `alert_recipients`.
   - Computes great-circle distance via Haversine formula.
   - Selects nearest eligible recipient within `MAX_ALERT_DISTANCE_KM`.
5. **SMS Notification Dispatch**:
   - `MockSmsProvider` (Development): Formats and stores simulated message, logs to console, sets status `SIMULATED`.
   - `RealSmsProvider` (Production): Dispatches to cellular SMS gateway.
6. **GIS Dashboard Display**:
   - Displays alert location on Leaflet map, color-coded by severity.
   - Shows recipient mapping, distance, and multi-temporal trajectory.
