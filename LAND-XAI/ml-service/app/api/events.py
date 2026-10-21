import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query, Response

from app.schemas.events import (
    ChangeEventResponse,
    ChangeEventCreate,
    EventSummaryResponse,
    GenerateEventsResponse
)
from app.services.event_service import EventService

logger = logging.getLogger(__name__)
router = APIRouter()

event_service = EventService()

@router.get("", response_model=List[ChangeEventResponse])
def get_events(
    change_type: Optional[str] = Query(None, description="Filter by change type (persistent, sudden, gradual, seasonal, anomalous)"),
    persistence_level: Optional[str] = Query(None, description="Filter by persistence tier (stable, seasonal, temporary, uncertain, persistent)"),
    min_severity: Optional[float] = Query(None, description="Minimum ecological severity threshold (0.0 to 1.0)"),
    min_confidence: Optional[float] = Query(None, description="Minimum composite confidence threshold (0.0 to 1.0)"),
    search: Optional[str] = Query(None, description="Search query across code, station, class"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0)
):
    """Retrieves filtered list of registered Land Transformation Events."""
    return event_service.get_events(
        change_type=change_type,
        persistence_level=persistence_level,
        min_severity=min_severity,
        min_confidence=min_confidence,
        search=search,
        limit=limit,
        offset=offset
    )

@router.get("/summary", response_model=EventSummaryResponse)
def get_events_summary():
    """Returns aggregated system-level statistics for all registered events."""
    return event_service.get_summary()

@router.get("/export/csv")
def export_events_csv(
    change_type: Optional[str] = Query(None),
    persistence_level: Optional[str] = Query(None),
    min_severity: Optional[float] = Query(None)
):
    """Exports events into a downloadable CSV document."""
    csv_content = event_service.export_csv(
        change_type=change_type,
        persistence_level=persistence_level,
        min_severity=min_severity
    )
    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=landxai_events.csv"}
    )

@router.get("/export/geojson")
def export_events_geojson(
    change_type: Optional[str] = Query(None),
    persistence_level: Optional[str] = Query(None),
    min_severity: Optional[float] = Query(None)
):
    """Exports events into RFC 7946 standard GeoJSON FeatureCollection."""
    return event_service.export_geojson(
        change_type=change_type,
        persistence_level=persistence_level,
        min_severity=min_severity
    )

@router.post("/generate", response_model=GenerateEventsResponse)
def generate_events(
    cube_id: str = Query("CUBE-BLR-2022-2026", description="Source data cube")
):
    """Auto-generates official KRL-NNNNNN events from Phase 6 verified persistent transformations."""
    generated = event_service.generate_events_from_verification(cube_id=cube_id)
    return {
        "generated_count": len(generated),
        "message": f"Successfully processed verified transformations. {len(generated)} new events registered.",
        "events": generated
    }

@router.post("", response_model=ChangeEventResponse)
def create_event(request: ChangeEventCreate):
    """Manually registers a new transformation event."""
    data = request.dict()
    # format coordinates to geometry
    data["geometry"] = {"type": "Point", "coordinates": request.coordinates}
    return event_service.create_event(data)

@router.get("/{event_code}", response_model=ChangeEventResponse)
def get_event_by_code(event_code: str):
    """Retrieves a single transformation event by KRL-NNNNNN code or numeric ID."""
    ev = event_service.get_event(event_code)
    if not ev:
        raise HTTPException(
            status_code=404,
            detail=f"Event '{event_code}' not found."
        )
    return ev
