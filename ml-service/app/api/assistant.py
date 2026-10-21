import logging
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException

from app.schemas.assistant import (
    AssistantQuery,
    AssistantResponse,
    AssistantCapabilitiesResponse
)
from app.services.assistant.geospatial_assistant_engine import GeospatialAssistantEngine

logger = logging.getLogger(__name__)
router = APIRouter()

assistant_engine = GeospatialAssistantEngine()

@router.post("/query", response_model=AssistantResponse)
def query_assistant(request: AssistantQuery):
    """
    Submits a natural language geospatial question to the AI Assistant.
    Retrieves verified analytical facts directly from the database and ML modules.
    Guaranteed zero hallucination with deterministic scientific fallback.
    """
    try:
        return assistant_engine.query(
            question=request.question,
            study_area=request.study_area or "Bengaluru Urban",
            include_geojson=request.include_geojson if request.include_geojson is not None else True
        )
    except Exception as e:
        logger.error(f"Error executing assistant query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/capabilities", response_model=AssistantCapabilitiesResponse)
def get_assistant_capabilities():
    """
    Returns supported analytical intents, factual grounding databases, and LLM status.
    """
    try:
        return assistant_engine.get_capabilities()
    except Exception as e:
        logger.error(f"Error fetching capabilities: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/suggested-prompts")
def get_suggested_prompts():
    """
    Returns curated analytical prompts for one-click exploration.
    """
    return [
        {
            "category": "Risk Intelligence",
            "prompt": "Which monitoring stations are at highest risk of land transformation over the next 3 years?"
        },
        {
            "category": "Spatial Hotspots",
            "prompt": "Where are the active transformation hotspot clusters and what are the dominant corridors?"
        },
        {
            "category": "Persistent Changes",
            "prompt": "What persistent land-cover transformation events have been verified in Bengaluru Urban?"
        },
        {
            "category": "Early Warning & SMS",
            "prompt": "What early warning alerts have been triggered and who is the authorized recipient?"
        },
        {
            "category": "Explainable AI",
            "prompt": "What are the top environmental and proximity features driving transformation risk?"
        },
        {
            "category": "Emergency Routing",
            "prompt": "Show authorized emergency alert recipients and their Haversine coverage radius."
        }
    ]
