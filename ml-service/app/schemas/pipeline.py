"""
Phase 15: Self-Updating Pipeline Pydantic Schemas.
Models observation ingestion requests, cascade execution stages,
lineage DAGs, versioning registries, and downstream impact reports.
"""

from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class ObservationIngestRequest(BaseModel):
    source: str = Field("sentinel2", description="Satellite data source (sentinel2, dynamic_world, esa_worldcover)")
    scene_id: str = Field(..., description="Unique satellite scene identifier (e.g., S2A_MSIL2A_20261125_T43PGQ)")
    acquisition_date: str = Field(..., description="Acquisition date (YYYY-MM-DD)")
    cloud_cover_pct: float = Field(..., ge=0.0, le=100.0, description="Cloud cover percentage")
    study_area_id: Optional[int] = Field(2, description="Target study area ID (Bengaluru Urban = 2)")
    study_area_name: Optional[str] = Field("Bengaluru Urban", description="Target study area name")
    spectral_payload: Optional[Dict[str, Any]] = Field(None, description="Pre-computed or raw spectral band reflectance values")
    trigger_cascade: bool = Field(True, description="Whether to automatically cascade downstream updates")


class PipelineStageStatus(BaseModel):
    stage_id: int
    stage_name: str
    status: str = Field(..., description="PENDING, RUNNING, COMPLETED, FAILED, SKIPPED")
    duration_ms: float
    description: str
    details: Dict[str, Any] = Field(default_factory=dict)


class CascadeExecutionSummary(BaseModel):
    job_id: str
    scene_id: str
    status: str = Field(..., description="SUCCESS, PARTIAL, FAILED")
    started_at: str
    completed_at: str
    total_duration_ms: float
    stages: List[PipelineStageStatus]
    version_info: Dict[str, Any]
    downstream_impacts: Dict[str, Any]


class LineageNode(BaseModel):
    node_id: str
    node_type: str = Field(..., description="OBSERVATION, PREPROCESSING, DATACUBE, LULC_MODEL, EVENT, MEMORY, RISK_MODEL, HOTSPOT, ALERT")
    name: str
    version: str
    created_at: str
    metadata: Dict[str, Any] = Field(default_factory=dict)


class LineageEdge(BaseModel):
    source_id: str
    target_id: str
    relationship: str = Field(..., description="INGESTED_INTO, PREPROCESSED_BY, FEEDS_DATACUBE, CLASSIFIED_BY, TRIGGERS_EVENT, UPDATES_MEMORY, RECALCULATES_RISK, DETECTS_HOTSPOT, DISPATCHES_ALERT")


class LineageDAG(BaseModel):
    nodes: List[LineageNode]
    edges: List[LineageEdge]
    study_area: str
    generated_at: str


class VersioningRegistry(BaseModel):
    datacube_version: str
    lulc_model_version: str
    risk_model_version: str
    total_observations_ingested: int
    last_ingestion_date: str
    active_epoch_depth: int
    system_integrity: str
