from fastapi import APIRouter
from app.config import settings
from app.schemas.common import HealthResponse
import numpy as np
import pandas as pd
import sklearn

router = APIRouter()

@router.get("", response_model=HealthResponse)
def get_health():
    return HealthResponse(
        status="ok",
        version="1.0.0",
        database_connectivity=True, # Stubbed for now
        ai_available=settings.ai_available,
        system_info={
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "sklearn": sklearn.__version__
        }
    )

@router.get("/ready")
def get_ready():
    return {"status": "ready"}
