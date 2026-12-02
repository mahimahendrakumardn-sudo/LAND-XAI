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
        res = assistant_engine.query(
            question=request.question,
            study_area=request.study_area or "Bengaluru Urban",
            include_geojson=request.include_geojson if request.include_geojson is not None else True
        )
        try:
            from app.services.db_storage_service import DatabaseStorageService
            DatabaseStorageService().log_transaction(
                "ASSISTANT_QUERY",
                "ai_assistant",
                request.study_area or "Bengaluru Urban",
                f"AI Assistant query: {request.question[:70]}",
                1.5
            )
        except Exception:
            pass
        return res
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
    Returns curated analytical prompts covering all project domains for one-click exploration.
    """
    return [
        {
            "category": "System Architecture",
            "prompt": "What is the complete system architecture, microservices stack, and network port configuration?"
        },
        {
            "category": "SMS Hardware (Module 19)",
            "prompt": "How does the physical SIM cellular SMS dispatch work on Realme 11x 5G via ADB?"
        },
        {
            "category": "Statewide Coverage",
            "prompt": "Show all 31 districts across Karnataka's 4 administrative divisions and monitoring coverage."
        },
        {
            "category": "Risk Forecasting",
            "prompt": "Which monitoring stations are at highest risk of land transformation over the next 3 years?"
        },
        {
            "category": "Spatial Hotspots",
            "prompt": "Where are the active DBSCAN transformation hotspot clusters and what are the dominant corridors?"
        },
        {
            "category": "Persistent Verification",
            "prompt": "What are the 5 stages of the persistent change verification protocol and their formulas?"
        },
        {
            "category": "Scientific Benchmarks",
            "prompt": "What is the empirical validation accuracy, Pontius decomposition, and confusion matrix?"
        },
        {
            "category": "Satellite & Preprocessing",
            "prompt": "What satellite constellations are used and how does SCL cloud masking and Medoid compositing work?"
        },
        {
            "category": "Explainable AI (SHAP)",
            "prompt": "What are the top environmental and proximity features driving transformation risk?"
        },
        {
            "category": "Recipients Registry",
            "prompt": "Who are the authorized emergency alert recipients and how does Haversine dispatch work?"
        },
        {
            "category": "Project Setup",
            "prompt": "How do I run the project locally with start.bat and connect my phone for USB debugging?"
        },
        {
            "category": "UN SDG Alignment",
            "prompt": "How does the LAND-XAI project map to the UN Sustainable Development Goals (SDGs)?"
        }
    ]
