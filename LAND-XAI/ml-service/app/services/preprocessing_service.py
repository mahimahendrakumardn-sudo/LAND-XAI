import logging
from typing import Dict, Any, List, Optional
from app.services.preprocessing.pipeline import PreprocessingPipeline

logger = logging.getLogger(__name__)

class PreprocessingService:
    """
    Service managing preprocessing jobs, scene transformations, and pipeline execution logs.
    """

    def __init__(self):
        self.pipeline = PreprocessingPipeline()
        self._jobs_store: Dict[str, Dict[str, Any]] = {}

    def process_observation(
        self,
        scene_id: str,
        source: str = "sentinel2",
        acquisition_date: Optional[str] = None,
        cloud_cover_pct: float = 5.0,
        metadata: Optional[Dict[str, Any]] = None,
        clip_bbox: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        Executes the multi-stage scientific preprocessing workflow for an observation scene.
        """
        result = self.pipeline.process_observation(
            scene_id=scene_id,
            source=source,
            acquisition_date=acquisition_date,
            cloud_cover_pct=cloud_cover_pct,
            metadata=metadata,
            clip_bbox=clip_bbox
        )

        job_id = result.get("job_id")
        self._jobs_store[job_id] = result
        return result

    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves execution status and audit logs for a preprocessing job."""
        return self._jobs_store.get(job_id)

    def list_jobs(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Lists recent preprocessing jobs."""
        jobs = list(self._jobs_store.values())
        return jobs[-limit:]
