import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.memory import (
    MemoryRecordCreate,
    MemoryRecordResponse,
    MemoryUnitTimelineResponse,
    MemoryQueryResponse,
    MemoryStatsResponse,
    NeighboringEventSchema
)
from app.services.memory_service import MemoryService

logger = logging.getLogger(__name__)
router = APIRouter()

memory_service = MemoryService()

@router.get("/stats", response_model=MemoryStatsResponse)
def get_memory_stats():
    """Returns system-wide aggregated metrics on transformation memory."""
    return memory_service.get_stats()

@router.get("/unit/{location_id}", response_model=MemoryUnitTimelineResponse)
def get_unit_timeline(location_id: str):
    """Retrieves full chronological memory timeline, metrics, and topological neighbors for a spatial unit."""
    timeline = memory_service.get_unit_timeline(location_id)
    if not timeline:
        raise HTTPException(
            status_code=404,
            detail=f"Spatial unit '{location_id}' not found in transformation memory."
        )
    return timeline

@router.get("/neighbors/{location_id}", response_model=List[NeighboringEventSchema])
def get_unit_neighbors(
    location_id: str,
    radius_km: float = Query(25.0, ge=1.0, le=100.0, description="Spatial search radius in kilometers")
):
    """Retrieves all registered transformation events situated within the specified radius of the spatial unit."""
    neighbors = memory_service.find_neighbors(location_id, max_radius_km=radius_km)
    return neighbors

@router.get("/query", response_model=MemoryQueryResponse)
def query_memory(
    location_id: Optional[str] = Query(None, description="Filter by location identifier"),
    lulc_class: Optional[str] = Query(None, description="Filter by LULC class"),
    start_date: Optional[str] = Query(None, description="Start date filter (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="End date filter (YYYY-MM-DD)"),
    min_confidence: Optional[float] = Query(None, ge=0.0, le=1.0, description="Minimum confidence threshold"),
    has_event: Optional[bool] = Query(None, description="Filter records associated with an official change event"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0)
):
    """Queries memory records with multi-attribute filtering."""
    total, records = memory_service.query_memory(
        location_id=location_id,
        lulc_class=lulc_class,
        start_date=start_date,
        end_date=end_date,
        min_confidence=min_confidence,
        has_event=has_event,
        limit=limit,
        offset=offset
    )
    return {
        "total_matched": total,
        "limit": limit,
        "offset": offset,
        "records": records
    }

@router.post("/record", response_model=MemoryRecordResponse, status_code=status.HTTP_201_CREATED)
def append_memory_record(record_in: MemoryRecordCreate):
    """
    Appends a new observation record to the immutable transformation memory.
    Rejects overwriting existing historical dates to preserve provenance.
    """
    try:
        record_dict = record_in.dict()
        created = memory_service.append_record(record_dict)
        return created
    except ValueError as ve:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(ve)
        )
    except Exception as e:
        logger.error(f"Error appending memory record: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
