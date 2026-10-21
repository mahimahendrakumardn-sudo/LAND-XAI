from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class ApiResponse(BaseModel):
    status: str
    message: Optional[str] = None
    data: Optional[Dict[str, Any]] = None

class HealthResponse(BaseModel):
    status: str
    version: str
    database_connectivity: bool
    ai_available: bool
    system_info: Dict[str, str]

class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    size: int
    pages: int

class NotImplementedResponse(BaseModel):
    status: str
    module: str
    phase: int
    message: str
