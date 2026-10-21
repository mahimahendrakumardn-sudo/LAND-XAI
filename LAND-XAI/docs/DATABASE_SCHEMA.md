# LAND-XAI Database Schema Documentation

## Core Tables (01_init.sql)
1. `users`: Authentication and user roles.
2. `study_areas`: Spatial polygons for Karnataka state, districts, taluks, and pilot sites.
3. `satellite_observations`: Metadata for Sentinel-2, Dynamic World, WorldCover scenes.
4. `processing_jobs`: Preprocessing pipeline execution logs and job statuses.
5. `model_versions`: Registry for Random Forest, XGBoost, and foundation models.
6. `lulc_predictions`: Pixel and spatial unit LULC classification predictions.
7. `lulc_probabilities`: Posterior probability distribution per class.
8. `change_events`: Identified land transformation events with trajectories.
9. `transformation_memory`: Historical state memory per spatial unit.
10. `transition_statistics`: Class transition matrices and annual rates.
11. `risk_predictions`: Future vulnerability risk predictions.
12. `risk_features`: SHAP explanations and feature contributions.
13. `hotspots`: Spatial clusters of high transformation risk.
14. `alerts`: System-generated alerts.
15. `validation_results`: Accuracy, precision, recall, and ROC-AUC metrics.

---

## Module 19: Alert & SMS Notification Tables (02_alerts_sms.sql)

### 1. `alert_recipients`
Stores authorized registered recipients (disaster response, forest department, municipal officers).
- `id` (SERIAL PRIMARY KEY)
- `name` (VARCHAR NOT NULL): Officer full name
- `role` (VARCHAR NOT NULL): Designation / role
- `phone_number` (VARCHAR NOT NULL): Authorized telephone contact (loaded via env vars in demo)
- `area` (VARCHAR): Assigned administrative jurisdiction
- `latitude` (NUMERIC(10,6)): Geographic base coordinate
- `longitude` (NUMERIC(10,6)): Geographic base coordinate
- `alert_types` (JSONB): Array of subscribed alert categories
- `is_active` (BOOLEAN): Status flag
- `is_verified` (BOOLEAN): Verification flag
- `is_demo` (BOOLEAN): Flag for test/demo accounts
- `created_at`, `updated_at` (TIMESTAMPTZ)

### 2. `alerts` (Extended Fields)
- `message` (TEXT): Rendered SMS alert text
- `latitude`, `longitude` (NUMERIC(10,6)): Affected coordinates
- `affected_area` (NUMERIC(10,4)): Area affected in sq km
- `observation_start`, `observation_end` (DATE): Temporal verification window
- `confidence` (NUMERIC(5,4)): Statistical confidence
- `fingerprint` (VARCHAR(128)): Deterministic hash for duplicate prevention
- `notification_status` (VARCHAR): Delivery status (`SIMULATED`, `SENT`, `RECIPIENT_NOT_FOUND`)

### 3. `alert_recipients_map`
Records spatial routing decisions and distances.
- `id` (SERIAL PRIMARY KEY)
- `alert_id` (INTEGER REFERENCES alerts(id))
- `recipient_id` (INTEGER REFERENCES alert_recipients(id))
- `distance_km` (NUMERIC(8,3)): Great-circle distance via Haversine formula
- `notification_status` (VARCHAR): Dispatch state
- `sent_at` (TIMESTAMPTZ)
- `provider_message_id` (VARCHAR)

### 4. `sms_notifications`
Audit log of all SMS messages dispatched or simulated.
- `id` (SERIAL PRIMARY KEY)
- `alert_id` (INTEGER REFERENCES alerts(id))
- `recipient_id` (INTEGER REFERENCES alert_recipients(id))
- `phone_number` (VARCHAR): Masked destination phone
- `message` (TEXT): Full message body
- `provider` (VARCHAR): `mock` or cellular gateway
- `status` (VARCHAR): `SIMULATED`, `SENT`, `FAILED`
- `provider_message_id` (VARCHAR)
- `simulated` (BOOLEAN): True for development mode
- `sent_at`, `created_at` (TIMESTAMPTZ)
