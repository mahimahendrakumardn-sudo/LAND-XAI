from sqlalchemy import Column, Integer, BigInteger, String, Float, Numeric, Date, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from geoalchemy2 import Geometry
from sqlalchemy.orm import relationship
from app.database.session import Base
import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True)
    password_hash = Column(String)
    role = Column(String, server_default='viewer')
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), onupdate=datetime.datetime.utcnow)

class StudyArea(Base):
    __tablename__ = "study_areas"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    area_type = Column(String, nullable=False)
    parent_id = Column(Integer, ForeignKey("study_areas.id"))
    geometry = Column(Geometry('MULTIPOLYGON', srid=4326), nullable=False)
    properties = Column(JSONB)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), onupdate=datetime.datetime.utcnow)
    
    parent = relationship("StudyArea", remote_side=[id])

class SatelliteObservation(Base):
    __tablename__ = "satellite_observations"
    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, nullable=False)
    scene_id = Column(String, unique=True)
    acquisition_date = Column(Date, nullable=False)
    study_area_id = Column(Integer, ForeignKey("study_areas.id"))
    cloud_cover_pct = Column(Numeric(5, 2))
    geometry = Column(Geometry('POLYGON', srid=4326))
    bands = Column(JSONB)
    quality_score = Column(Numeric(5, 4))
    processing_status = Column(String, server_default='pending')
    metadata = Column(JSONB)  # avoid shadowing metadata property
    storage_path = Column(String)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), onupdate=datetime.datetime.utcnow)
    
    study_area = relationship("StudyArea")

class ProcessingJob(Base):
    __tablename__ = "processing_jobs"
    id = Column(Integer, primary_key=True, index=True)
    observation_id = Column(Integer, ForeignKey("satellite_observations.id"))
    job_type = Column(String, nullable=False)
    status = Column(String, server_default='queued')
    parameters = Column(JSONB)
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    error_message = Column(Text)
    log_path = Column(String)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    
    observation = relationship("SatelliteObservation")

class ModelVersion(Base):
    __tablename__ = "model_versions"
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String, nullable=False)
    model_type = Column(String, nullable=False)
    version = Column(String, nullable=False)
    description = Column(Text)
    parameters = Column(JSONB)
    training_data_range = Column(JSONB)
    metrics = Column(JSONB)
    artifact_path = Column(String)
    is_active = Column(Boolean, server_default='false')
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)

class LULCPrediction(Base):
    __tablename__ = "lulc_predictions"
    id = Column(BigInteger, primary_key=True, index=True)
    observation_id = Column(Integer, ForeignKey("satellite_observations.id"), nullable=False)
    model_version_id = Column(Integer, ForeignKey("model_versions.id"), nullable=False)
    study_area_id = Column(Integer, ForeignKey("study_areas.id"), nullable=False)
    prediction_date = Column(Date, nullable=False)
    predicted_class = Column(String, nullable=False)
    confidence = Column(Numeric(5, 4))
    geometry = Column(Geometry('POINT', srid=4326), nullable=False)
    pixel_x = Column(Integer)
    pixel_y = Column(Integer)
    processing_date = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    source = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    
    observation = relationship("SatelliteObservation")
    model_version = relationship("ModelVersion")
    study_area = relationship("StudyArea")

class LULCProbability(Base):
    __tablename__ = "lulc_probabilities"
    id = Column(BigInteger, primary_key=True, index=True)
    prediction_id = Column(BigInteger, ForeignKey("lulc_predictions.id"), nullable=False)
    class_name = Column(String, nullable=False)
    probability = Column(Numeric(7, 6), nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    
    prediction = relationship("LULCPrediction")

class ChangeEvent(Base):
    __tablename__ = "change_events"
    id = Column(Integer, primary_key=True, index=True)
    event_code = Column(String, unique=True, nullable=False)
    study_area_id = Column(Integer, ForeignKey("study_areas.id"))
    location = Column(Geometry('POINT', srid=4326), nullable=False)
    previous_class = Column(String, nullable=False)
    current_class = Column(String, nullable=False)
    trajectory = Column(JSONB, nullable=False)
    change_type = Column(String, nullable=False)
    persistence_level = Column(String)
    first_detected_date = Column(Date)
    confirmed_date = Column(Date)
    confidence = Column(Numeric(5, 4))
    severity = Column(Numeric(5, 4))
    area_affected_sqm = Column(Numeric)
    spectral_evidence = Column(JSONB)
    spatial_consistency = Column(Numeric(5, 4))
    observation_count = Column(Integer)
    model_version_id = Column(Integer, ForeignKey("model_versions.id"))
    metadata_json = Column('metadata', JSONB) # avoid name collision
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), onupdate=datetime.datetime.utcnow)
    
    study_area = relationship("StudyArea")
    model_version = relationship("ModelVersion")

class TransformationMemory(Base):
    __tablename__ = "transformation_memory"
    id = Column(BigInteger, primary_key=True, index=True)
    location_id = Column(String, nullable=False)
    study_area_id = Column(Integer, ForeignKey("study_areas.id"))
    location = Column(Geometry('POINT', srid=4326), nullable=False)
    observation_date = Column(Date, nullable=False)
    lulc_class = Column(String, nullable=False)
    probabilities = Column(JSONB)
    quality_score = Column(Numeric(5, 4))
    confidence = Column(Numeric(5, 4))
    source = Column(String)
    observation_id = Column(Integer, ForeignKey("satellite_observations.id"))
    change_event_id = Column(Integer, ForeignKey("change_events.id"))
    neighboring_events = Column(JSONB)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    
    study_area = relationship("StudyArea")
    observation = relationship("SatelliteObservation")
    change_event = relationship("ChangeEvent")

class TransitionStatistic(Base):
    __tablename__ = "transition_statistics"
    id = Column(Integer, primary_key=True, index=True)
    study_area_id = Column(Integer, ForeignKey("study_areas.id"), nullable=False)
    period_start = Column(Date, nullable=False)
    period_end = Column(Date, nullable=False)
    from_class = Column(String, nullable=False)
    to_class = Column(String, nullable=False)
    area_sqm = Column(Numeric)
    area_pct = Column(Numeric(7, 4))
    pixel_count = Column(Integer)
    annual_rate = Column(Numeric(7, 4))
    model_version_id = Column(Integer, ForeignKey("model_versions.id"))
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    
    study_area = relationship("StudyArea")
    model_version = relationship("ModelVersion")

class RiskPrediction(Base):
    __tablename__ = "risk_predictions"
    id = Column(Integer, primary_key=True, index=True)
    study_area_id = Column(Integer, ForeignKey("study_areas.id"), nullable=False)
    location = Column(Geometry('POINT', srid=4326), nullable=False)
    current_class = Column(String, nullable=False)
    predicted_risk_class = Column(String)
    risk_score = Column(Numeric(5, 4), nullable=False)
    risk_level = Column(String, nullable=False)
    prediction_horizon = Column(String)
    model_version_id = Column(Integer, ForeignKey("model_versions.id"), nullable=False)
    features_used = Column(JSONB)
    prediction_date = Column(Date, nullable=False)
    valid_until = Column(Date)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    
    study_area = relationship("StudyArea")
    model_version = relationship("ModelVersion")

class RiskFeature(Base):
    __tablename__ = "risk_features"
    id = Column(Integer, primary_key=True, index=True)
    risk_prediction_id = Column(Integer, ForeignKey("risk_predictions.id"), nullable=False)
    feature_name = Column(String, nullable=False)
    feature_value = Column(Numeric)
    shap_value = Column(Numeric)
    importance_rank = Column(Integer)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    
    risk_prediction = relationship("RiskPrediction")

class Hotspot(Base):
    __tablename__ = "hotspots"
    id = Column(Integer, primary_key=True, index=True)
    study_area_id = Column(Integer, ForeignKey("study_areas.id"), nullable=False)
    geometry = Column(Geometry('POLYGON', srid=4326), nullable=False)
    hotspot_level = Column(String, nullable=False)
    avg_risk_score = Column(Numeric(5, 4))
    area_sqm = Column(Numeric)
    event_count = Column(Integer)
    dominant_transition = Column(String)
    detection_date = Column(Date, nullable=False)
    model_version_id = Column(Integer, ForeignKey("model_versions.id"))
    metadata_json = Column('metadata', JSONB)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), onupdate=datetime.datetime.utcnow)
    
    study_area = relationship("StudyArea")
    model_version = relationship("ModelVersion")

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    study_area_id = Column(Integer, ForeignKey("study_areas.id"))
    location = Column(Geometry('POINT', srid=4326))
    change_event_id = Column(Integer, ForeignKey("change_events.id"))
    risk_prediction_id = Column(Integer, ForeignKey("risk_predictions.id"))
    severity = Column(String, nullable=False)
    status = Column(String, server_default='active')
    threshold_config = Column(JSONB)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), onupdate=datetime.datetime.utcnow)
    acknowledged_at = Column(DateTime(timezone=True))
    resolved_at = Column(DateTime(timezone=True))
    
    study_area = relationship("StudyArea")
    change_event = relationship("ChangeEvent")
    risk_prediction = relationship("RiskPrediction")

class ValidationResult(Base):
    __tablename__ = "validation_results"
    id = Column(Integer, primary_key=True, index=True)
    model_version_id = Column(Integer, ForeignKey("model_versions.id"), nullable=False)
    validation_type = Column(String, nullable=False)
    validation_method = Column(String, nullable=False)
    train_period_start = Column(Date)
    train_period_end = Column(Date)
    test_period_start = Column(Date)
    test_period_end = Column(Date)
    accuracy = Column(Numeric(7, 6))
    precision_score = Column(Numeric(7, 6))
    recall = Column(Numeric(7, 6))
    f1_score = Column(Numeric(7, 6))
    iou = Column(Numeric(7, 6))
    roc_auc = Column(Numeric(7, 6))
    confusion_matrix = Column(JSONB)
    spatial_validation = Column(JSONB)
    false_positives = Column(Integer)
    false_negatives = Column(Integer)
    temporal_consistency = Column(Numeric(7, 6))
    sample_size = Column(Integer)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), default=datetime.datetime.utcnow)
    
    model_version = relationship("ModelVersion")
