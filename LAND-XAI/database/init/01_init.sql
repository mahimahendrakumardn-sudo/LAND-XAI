-- Enable PostGIS
CREATE EXTENSION IF NOT EXISTS postgis;

-- 1. users
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR UNIQUE NOT NULL,
    email VARCHAR UNIQUE,
    password_hash VARCHAR,
    role VARCHAR DEFAULT 'viewer',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
COMMENT ON TABLE users IS 'System users and their roles';

-- 2. study_areas
CREATE TABLE study_areas (
    id SERIAL PRIMARY KEY,
    name VARCHAR NOT NULL,
    area_type VARCHAR NOT NULL CHECK (area_type IN ('state', 'district', 'taluk', 'custom')),
    parent_id INTEGER REFERENCES study_areas(id),
    geometry GEOMETRY(MultiPolygon, 4326) NOT NULL,
    properties JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
CREATE INDEX idx_study_areas_geom ON study_areas USING GIST (geometry);
COMMENT ON TABLE study_areas IS 'Hierarchical administrative boundaries and custom study regions';

-- 3. satellite_observations
CREATE TABLE satellite_observations (
    id SERIAL PRIMARY KEY,
    source VARCHAR NOT NULL CHECK (source IN ('sentinel2', 'dynamic_world', 'esa_worldcover', 'hls')),
    scene_id VARCHAR UNIQUE,
    acquisition_date DATE NOT NULL,
    study_area_id INTEGER REFERENCES study_areas(id),
    cloud_cover_pct NUMERIC(5,2),
    geometry GEOMETRY(Polygon, 4326),
    bands JSONB,
    quality_score NUMERIC(5,4),
    processing_status VARCHAR DEFAULT 'pending',
    metadata JSONB,
    storage_path VARCHAR,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
CREATE INDEX idx_sat_obs_source ON satellite_observations (source);
CREATE INDEX idx_sat_obs_date ON satellite_observations (acquisition_date);
CREATE INDEX idx_sat_obs_area ON satellite_observations (study_area_id);
CREATE INDEX idx_sat_obs_status ON satellite_observations (processing_status);
COMMENT ON TABLE satellite_observations IS 'Metadata for satellite imagery data';

-- 4. processing_jobs
CREATE TABLE processing_jobs (
    id SERIAL PRIMARY KEY,
    observation_id INTEGER REFERENCES satellite_observations(id),
    job_type VARCHAR NOT NULL,
    status VARCHAR DEFAULT 'queued',
    parameters JSONB,
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    error_message TEXT,
    log_path VARCHAR,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
COMMENT ON TABLE processing_jobs IS 'Background processing jobs for imagery analysis';

-- 5. model_versions
CREATE TABLE model_versions (
    id SERIAL PRIMARY KEY,
    model_name VARCHAR NOT NULL,
    model_type VARCHAR NOT NULL CHECK (model_type IN ('lulc_classifier', 'change_detector', 'risk_predictor')),
    version VARCHAR NOT NULL,
    description TEXT,
    parameters JSONB,
    training_data_range JSONB,
    metrics JSONB,
    artifact_path VARCHAR,
    is_active BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(model_name, version)
);
COMMENT ON TABLE model_versions IS 'Machine learning models metadata and references';

-- 6. lulc_predictions
CREATE TABLE lulc_predictions (
    id BIGSERIAL PRIMARY KEY,
    observation_id INTEGER NOT NULL REFERENCES satellite_observations(id),
    model_version_id INTEGER NOT NULL REFERENCES model_versions(id),
    study_area_id INTEGER NOT NULL REFERENCES study_areas(id),
    prediction_date DATE NOT NULL,
    predicted_class VARCHAR NOT NULL,
    confidence NUMERIC(5,4),
    geometry GEOMETRY(Point, 4326) NOT NULL,
    pixel_x INTEGER,
    pixel_y INTEGER,
    processing_date TIMESTAMPTZ DEFAULT NOW(),
    source VARCHAR NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_lulc_pred_obs ON lulc_predictions (observation_id);
CREATE INDEX idx_lulc_pred_area ON lulc_predictions (study_area_id);
CREATE INDEX idx_lulc_pred_class ON lulc_predictions (predicted_class);
CREATE INDEX idx_lulc_pred_date ON lulc_predictions (prediction_date);
CREATE INDEX idx_lulc_pred_geom ON lulc_predictions USING GIST (geometry);
COMMENT ON TABLE lulc_predictions IS 'Land Use/Land Cover class predictions at specific locations';

-- 7. lulc_probabilities
CREATE TABLE lulc_probabilities (
    id BIGSERIAL PRIMARY KEY,
    prediction_id BIGINT NOT NULL REFERENCES lulc_predictions(id),
    class_name VARCHAR NOT NULL,
    probability NUMERIC(7,6) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_lulc_prob_pred ON lulc_probabilities (prediction_id);
COMMENT ON TABLE lulc_probabilities IS 'Detailed probability distributions for predictions';

-- 8. change_events
CREATE TABLE change_events (
    id SERIAL PRIMARY KEY,
    event_code VARCHAR UNIQUE NOT NULL,
    study_area_id INTEGER REFERENCES study_areas(id),
    location GEOMETRY(Point, 4326) NOT NULL,
    previous_class VARCHAR NOT NULL,
    current_class VARCHAR NOT NULL,
    trajectory JSONB NOT NULL,
    change_type VARCHAR NOT NULL CHECK (change_type IN ('sudden', 'gradual', 'seasonal', 'persistent', 'anomalous')),
    persistence_level VARCHAR CHECK (persistence_level IN ('stable', 'seasonal', 'temporary', 'uncertain', 'persistent')),
    first_detected_date DATE,
    confirmed_date DATE,
    confidence NUMERIC(5,4),
    severity NUMERIC(5,4),
    area_affected_sqm NUMERIC,
    spectral_evidence JSONB,
    spatial_consistency NUMERIC(5,4),
    observation_count INTEGER,
    model_version_id INTEGER REFERENCES model_versions(id),
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
CREATE INDEX idx_change_geom ON change_events USING GIST (location);
CREATE INDEX idx_change_code ON change_events (event_code);
CREATE INDEX idx_change_area ON change_events (study_area_id);
CREATE INDEX idx_change_type ON change_events (change_type);
CREATE INDEX idx_change_persist ON change_events (persistence_level);
CREATE INDEX idx_change_first_date ON change_events (first_detected_date);
COMMENT ON TABLE change_events IS 'Detected LULC changes and transformation events over time';

-- 9. transformation_memory
CREATE TABLE transformation_memory (
    id BIGSERIAL PRIMARY KEY,
    location_id VARCHAR NOT NULL,
    study_area_id INTEGER REFERENCES study_areas(id),
    location GEOMETRY(Point, 4326) NOT NULL,
    observation_date DATE NOT NULL,
    lulc_class VARCHAR NOT NULL,
    probabilities JSONB,
    quality_score NUMERIC(5,4),
    confidence NUMERIC(5,4),
    source VARCHAR,
    observation_id INTEGER REFERENCES satellite_observations(id),
    change_event_id INTEGER REFERENCES change_events(id),
    neighboring_events JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(location_id, observation_date)
);
CREATE INDEX idx_trans_mem_geom ON transformation_memory USING GIST (location);
CREATE INDEX idx_trans_mem_loc_id ON transformation_memory (location_id);
CREATE INDEX idx_trans_mem_area ON transformation_memory (study_area_id);
CREATE INDEX idx_trans_mem_date ON transformation_memory (observation_date);
COMMENT ON TABLE transformation_memory IS 'Historical LULC context and state memory per location';

-- 10. transition_statistics
CREATE TABLE transition_statistics (
    id SERIAL PRIMARY KEY,
    study_area_id INTEGER NOT NULL REFERENCES study_areas(id),
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    from_class VARCHAR NOT NULL,
    to_class VARCHAR NOT NULL,
    area_sqm NUMERIC,
    area_pct NUMERIC(7,4),
    pixel_count INTEGER,
    annual_rate NUMERIC(7,4),
    model_version_id INTEGER REFERENCES model_versions(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(study_area_id, period_start, period_end, from_class, to_class)
);
COMMENT ON TABLE transition_statistics IS 'Aggregated class transition statistics by region and period';

-- 11. risk_predictions
CREATE TABLE risk_predictions (
    id SERIAL PRIMARY KEY,
    study_area_id INTEGER NOT NULL REFERENCES study_areas(id),
    location GEOMETRY(Point, 4326) NOT NULL,
    current_class VARCHAR NOT NULL,
    predicted_risk_class VARCHAR,
    risk_score NUMERIC(5,4) NOT NULL,
    risk_level VARCHAR NOT NULL CHECK (risk_level IN ('low', 'medium', 'high')),
    prediction_horizon VARCHAR,
    model_version_id INTEGER NOT NULL REFERENCES model_versions(id),
    features_used JSONB,
    prediction_date DATE NOT NULL,
    valid_until DATE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_risk_pred_geom ON risk_predictions USING GIST (location);
CREATE INDEX idx_risk_pred_area ON risk_predictions (study_area_id);
CREATE INDEX idx_risk_pred_level ON risk_predictions (risk_level);
CREATE INDEX idx_risk_pred_date ON risk_predictions (prediction_date);
COMMENT ON TABLE risk_predictions IS 'Future degradation or transition risk projections';

-- 12. risk_features
CREATE TABLE risk_features (
    id SERIAL PRIMARY KEY,
    risk_prediction_id INTEGER NOT NULL REFERENCES risk_predictions(id),
    feature_name VARCHAR NOT NULL,
    feature_value NUMERIC,
    shap_value NUMERIC,
    importance_rank INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
COMMENT ON TABLE risk_features IS 'Important features influencing risk predictions';

-- 13. hotspots
CREATE TABLE hotspots (
    id SERIAL PRIMARY KEY,
    study_area_id INTEGER NOT NULL REFERENCES study_areas(id),
    geometry GEOMETRY(Polygon, 4326) NOT NULL,
    hotspot_level VARCHAR NOT NULL CHECK (hotspot_level IN ('low', 'medium', 'high')),
    avg_risk_score NUMERIC(5,4),
    area_sqm NUMERIC,
    event_count INTEGER,
    dominant_transition VARCHAR,
    detection_date DATE NOT NULL,
    model_version_id INTEGER REFERENCES model_versions(id),
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ
);
CREATE INDEX idx_hotspots_geom ON hotspots USING GIST (geometry);
COMMENT ON TABLE hotspots IS 'Clustered regions of rapid change or high risk';

-- 14. alerts
CREATE TABLE alerts (
    id SERIAL PRIMARY KEY,
    alert_type VARCHAR NOT NULL CHECK (alert_type IN ('emerging_transformation', 'high_risk', 'persistent_change', 'rapid_change')),
    title VARCHAR NOT NULL,
    description TEXT,
    study_area_id INTEGER REFERENCES study_areas(id),
    location GEOMETRY(Point, 4326),
    change_event_id INTEGER REFERENCES change_events(id),
    risk_prediction_id INTEGER REFERENCES risk_predictions(id),
    severity VARCHAR NOT NULL CHECK (severity IN ('info', 'warning', 'critical')),
    status VARCHAR DEFAULT 'active' CHECK (status IN ('active', 'acknowledged', 'resolved', 'dismissed')),
    threshold_config JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ,
    acknowledged_at TIMESTAMPTZ,
    resolved_at TIMESTAMPTZ
);
CREATE INDEX idx_alerts_type ON alerts (alert_type);
CREATE INDEX idx_alerts_severity ON alerts (severity);
CREATE INDEX idx_alerts_status ON alerts (status);
CREATE INDEX idx_alerts_area ON alerts (study_area_id);
CREATE INDEX idx_alerts_created ON alerts (created_at);
COMMENT ON TABLE alerts IS 'System-generated alerts for critical events';

-- 15. validation_results
CREATE TABLE validation_results (
    id SERIAL PRIMARY KEY,
    model_version_id INTEGER NOT NULL REFERENCES model_versions(id),
    validation_type VARCHAR NOT NULL CHECK (validation_type IN ('lulc', 'change_detection', 'risk_prediction')),
    validation_method VARCHAR NOT NULL,
    train_period_start DATE,
    train_period_end DATE,
    test_period_start DATE,
    test_period_end DATE,
    accuracy NUMERIC(7,6),
    precision_score NUMERIC(7,6),
    recall NUMERIC(7,6),
    f1_score NUMERIC(7,6),
    iou NUMERIC(7,6),
    roc_auc NUMERIC(7,6),
    confusion_matrix JSONB,
    spatial_validation JSONB,
    false_positives INTEGER,
    false_negatives INTEGER,
    temporal_consistency NUMERIC(7,6),
    sample_size INTEGER,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
COMMENT ON TABLE validation_results IS 'Metrics and evaluations of model performance';

-- Insert Sample Data
INSERT INTO study_areas (name, area_type, geometry, properties)
VALUES (
    'Karnataka',
    'state',
    ST_Multi(ST_GeomFromText('POLYGON((74.0 11.5, 78.5 11.5, 78.5 18.5, 74.0 18.5, 74.0 11.5))', 4326)),
    '{"description": "Karnataka state bounding box approx"}'
);

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Bengaluru Urban',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((77.4 12.8, 77.8 12.8, 77.8 13.2, 77.4 13.2, 77.4 12.8))', 4326)),
    '{"description": "Bengaluru Urban district bounding box approx"}'
);
