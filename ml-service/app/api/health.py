from fastapi import APIRouter
from app.config import settings
from app.schemas.common import HealthResponse
from app.services.db_storage_service import DatabaseStorageService
import numpy as np
import pandas as pd
import sklearn

router = APIRouter()

@router.get("", response_model=HealthResponse)
def get_health():
    db_connected = False
    db_info = {}
    try:
        db = DatabaseStorageService()
        conn = db.get_connection()
        conn.execute("SELECT 1").fetchone()
        conn.close()
        stats = db.get_database_statistics()
        db_connected = True
        db_info = {
            "database_engine": "SQLite WAL (Runtime Active)",
            "database_records": str(stats.get("total_records_stored", 0)),
            "database_transactions": str(stats.get("total_write_transactions", 0)),
            "database_tables": str(stats.get("total_tables", 7)),
            "database_size_kb": str(stats.get("database_size_kb", 0)),
        }
    except Exception:
        db_connected = False
        db_info = {"database_engine": "Unavailable"}

    return HealthResponse(
        status="ok",
        version="1.0.0",
        database_connectivity=db_connected,
        ai_available=settings.ai_available,
        system_info={
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "sklearn": sklearn.__version__,
            **db_info
        }
    )

@router.get("/ready")
def get_ready():
    return {"status": "ready"}
