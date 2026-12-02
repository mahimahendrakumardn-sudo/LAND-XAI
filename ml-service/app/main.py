import os
import logging
import asyncio
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse, FileResponse
import uvicorn

from app.config import settings
# from app.database.session import engine # Checking DB on startup
# from app.api import router as api_router # Ensure to create central router or include individually

app = FastAPI(
    title='LAND-XAI ML Service',
    description='AI/ML Engine for Karnataka Land Transformation Intelligence',
    version='1.0.0',
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Avoid circular imports by importing routers here or having an api router.
# Using individual includes for now:
from app.api.health import router as health_router
from app.api.satellite import router as satellite_router
from app.api.preprocessing import router as preprocessing_router
from app.api.lulc import router as lulc_router
from app.api.change import router as change_router
from app.api.risk import router as risk_router
from app.api.explainability import router as explainability_router
from app.api.assistant import router as assistant_router
from app.api.datacube import router as datacube_router
from app.api.alerts import router as alerts_router
from app.api.verification import router as verification_router
from app.api.events import router as events_router
from app.api.memory import router as memory_router
from app.api.uncertainty import router as uncertainty_router
from app.api.transitions import router as transitions_router
from app.api.hotspots import router as hotspots_router
from app.api.early_warning import router as early_warning_router
from app.api.pipeline import router as pipeline_router
from app.api.gis import router as gis_router
from app.api.validation import router as validation_router
from app.api.study_areas import router as study_areas_router
from app.api.carbon import router as carbon_router
from app.api.auth import router as auth_router
from app.api.database import router as database_router

app.include_router(health_router, prefix="/api/health", tags=["Health"])
app.include_router(auth_router, prefix="/api/auth", tags=["Access Control & Authentication"])
app.include_router(database_router, prefix="/api/database", tags=["Database Persistence & Transactions"])
app.include_router(carbon_router, prefix="/api/carbon", tags=["SDG 13 Carbon & Climate Action"])
app.include_router(study_areas_router, prefix="/api/study-areas", tags=["Study Areas"])
app.include_router(satellite_router, prefix="/api/satellite", tags=["Satellite"])
app.include_router(preprocessing_router, prefix="/api/preprocessing", tags=["Preprocessing"])
app.include_router(datacube_router, prefix="/api/datacube", tags=["Data Cube"])
app.include_router(gis_router, prefix="/api/gis", tags=["Advanced GIS Dashboard"])
app.include_router(validation_router, prefix="/api/validation", tags=["Research Validation & Benchmarking"])
app.include_router(alerts_router, prefix="/api", tags=["Alerts & SMS Notifications"])
app.include_router(early_warning_router, prefix="/api/early-warning", tags=["Early Warning System"])
app.include_router(pipeline_router, prefix="/api/pipeline", tags=["Self-Updating Pipeline"])
app.include_router(lulc_router, prefix="/api/lulc", tags=["LULC"])
app.include_router(change_router, prefix="/api/change", tags=["Change Detection"])
app.include_router(verification_router, prefix="/api/verification", tags=["Persistent Change Verification"])
app.include_router(events_router, prefix="/api/events", tags=["Land Transformation Events"])
app.include_router(memory_router, prefix="/api/memory", tags=["Land Transformation Memory"])
app.include_router(uncertainty_router, prefix="/api/uncertainty", tags=["Uncertainty Engine"])
app.include_router(transitions_router, prefix="/api/transitions", tags=["Transition Analysis"])
app.include_router(risk_router, prefix="/api/risk", tags=["Risk"])
app.include_router(hotspots_router, prefix="/api/hotspots", tags=["Hotspots"])
app.include_router(explainability_router, prefix="/api/explain", tags=["Explainability"])
app.include_router(assistant_router, prefix="/api/assistant", tags=["Assistant"])

@app.on_event("startup")
async def startup_event():
    logging.info("Starting LAND-XAI ML Service")
    logging.info(f"Database URL configured: {settings.database_url.replace(settings.postgres_password, '***')}")
    if settings.ai_available:
        logging.info("AI Assistant is available.")
    else:
        logging.warning("AI Assistant is NOT available. Check OPENAI_API_KEY.")

    # Start Karnataka Automated Background Change & Hotspot Detection Loop
    try:
        from app.services.pipeline.karnataka_auto_updater import karnataka_auto_updater
        asyncio.create_task(karnataka_auto_updater.start_background_loop())
        logging.info("[AUTO-UPDATER] Karnataka automated background hotspot & change detection loop started.")
    except Exception as e:
        logging.error(f"[AUTO-UPDATER] Failed to start auto updater loop: {e}")

@app.get("/")
async def root():
    return RedirectResponse(url="/docs")

@app.get("/api/download/clean-zip")
@app.get("/api/download/project-zip")
async def download_clean_zip():
    """
    Direct HTTP file download endpoint for the clean LAND-XAI project ZIP archive.
    """
    clean_zip = "C:/Users/Admin/.gemini/antigravity/scratch/LAND-XAI-Clean-Source.zip"
    fallback_zip = "C:/Users/Admin/.gemini/antigravity/scratch/LAND-XAI.zip"
    zip_path = clean_zip if os.path.exists(clean_zip) else fallback_zip
    
    if not os.path.exists(zip_path):
        raise HTTPException(status_code=404, detail="Project ZIP archive not found")
    return FileResponse(
        path=zip_path,
        media_type="application/zip",
        filename="LAND-XAI-Clean-Source.zip",
        headers={"Content-Disposition": "attachment; filename=LAND-XAI-Clean-Source.zip"}
    )

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=settings.ml_service_port, reload=True)
