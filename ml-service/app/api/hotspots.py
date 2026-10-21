"""
Phase 12: Hotspot Detection REST API Endpoints.
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from app.schemas.hotspots import (
    HotspotSchema,
    HotspotSummarySchema,
    HotspotDetectionRequest
)
from app.services.hotspot_service import HotspotService

router = APIRouter()
hotspot_service = HotspotService()

@router.get("", response_model=List[HotspotSchema])
@router.get("/", response_model=List[HotspotSchema])
def get_hotspots(
    hotspot_level: Optional[str] = Query(None, description="Filter: LOW, MEDIUM, HIGH, ALL"),
    min_risk_score: Optional[float] = Query(None, description="Minimum average risk score")
):
    """
    Returns detected spatial land transformation hotspots with constituent parcels and bounding geometries.
    """
    return hotspot_service.get_hotspots(hotspot_level=hotspot_level, min_risk_score=min_risk_score)

@router.get("/summary", response_model=HotspotSummarySchema)
def get_hotspots_summary():
    """
    Returns aggregate spatial summary of active hotspots across the study area.
    """
    return hotspot_service.get_summary()

@router.get("/geojson")
def get_hotspots_geojson(
    hotspot_level: Optional[str] = Query(None, description="Filter: LOW, MEDIUM, HIGH, ALL")
):
    """
    Exports all active transformation hotspots as an RFC 7946 GeoJSON FeatureCollection.
    """
    return hotspot_service.get_geojson(hotspot_level=hotspot_level)

@router.get("/{identifier}", response_model=HotspotSchema)
def get_hotspot_by_id(identifier: str):
    """
    Returns full details, bounding polygon, and constituent points for a specific hotspot.
    """
    res = hotspot_service.get_hotspot_by_id(identifier)
    if not res:
        raise HTTPException(status_code=404, detail=f"Hotspot '{identifier}' not found.")
    return res

@router.post("/detect", response_model=List[HotspotSchema])
def run_hotspot_detection(request: HotspotDetectionRequest):
    """
    Executes on-demand spatial density clustering (DBSCAN) on candidate parcels.
    """
    try:
        return hotspot_service.detect_hotspots(request)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
