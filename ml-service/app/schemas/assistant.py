from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class AssistantQuery(BaseModel):
    question: str = Field(..., description="Natural language question from analyst")
    study_area: Optional[str] = Field("Bengaluru Urban", description="Target study area")
    include_geojson: Optional[bool] = Field(True, description="Whether to include relevant spatial GeoJSON")

class AssistantResponse(BaseModel):
    answer: str
    intent: str
    intent_confidence: float
    grounded_facts: List[Dict[str, Any]]
    spatial_features: Optional[Dict[str, Any]] = None
    suggested_followups: List[str]
    llm_enhanced: bool
    data_sources_consulted: List[str]
    execution_time_ms: float

class AssistantCapabilitiesResponse(BaseModel):
    supported_intents: List[Dict[str, Any]]
    total_intents: Optional[int] = None
    llm_available: bool
    grounding_databases: List[str]
    system_version: str
