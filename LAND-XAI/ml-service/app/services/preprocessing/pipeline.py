import os
import time
import logging
import datetime
import numpy as np
from typing import Dict, Any, List, Optional

from app.services.preprocessing.cloud_masking import CloudMaskingEngine
from app.services.preprocessing.spectral_indices import SpectralIndicesCalculator
from app.services.preprocessing.spatial_processor import SpatialProcessor

logger = logging.getLogger(__name__)

class PreprocessingPipeline:
    """
    Scientific Preprocessing Pipeline:
    Raw Satellite Observation
          ↓
    Quality Filtering
          ↓
    Cloud Masking & Shadow Screening
          ↓
    Spatial Alignment & Resampling
          ↓
    Reflectance Normalization
          ↓
    Spectral Indices Generation
          ↓
    Clean Validated Observation
    """

    def __init__(self, quality_threshold: float = 0.60, max_cloud_cover_pct: float = 25.0):
        self.quality_threshold = quality_threshold
        self.max_cloud_cover_pct = max_cloud_cover_pct
        self.cloud_masker = CloudMaskingEngine()
        self.spatial_processor = SpatialProcessor()

    def process_observation(
        self,
        scene_id: str,
        source: str = "sentinel2",
        acquisition_date: Optional[str] = None,
        cloud_cover_pct: float = 5.0,
        bands_data: Optional[Dict[str, np.ndarray]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        clip_bbox: Optional[List[float]] = None
    ) -> Dict[str, Any]:
        """
        Runs the full multi-stage preprocessing sequence with comprehensive audit logging.
        """
        start_time = time.time()
        job_id = f"JOB-PRE-{int(start_time * 1000)}"
        logs = []

        def log_step(stage: str, status: str, message: str, details: Optional[Dict[str, Any]] = None):
            entry = {
                "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
                "stage": stage,
                "status": status,
                "message": message,
                "details": details or {}
            }
            logs.append(entry)
            logger.info(f"[{job_id}][{stage}] {message}")

        log_step("INITIALIZATION", "STARTED", f"Initiating preprocessing for scene {scene_id} ({source})")

        # -------------------------------------------------------------
        # STAGE 1: Quality Filtering
        # -------------------------------------------------------------
        log_step("STAGE_1_QUALITY_FILTER", "RUNNING", f"Evaluating scene quality score and cloud threshold ({self.max_cloud_cover_pct}%)")
        
        quality_score = max(0.0, 1.0 - (cloud_cover_pct / 100.0))
        is_quality_passed = (cloud_cover_pct <= self.max_cloud_cover_pct) and (quality_score >= self.quality_threshold)

        stage_1_details = {
            "scene_id": scene_id,
            "cloud_cover_pct": cloud_cover_pct,
            "quality_score": round(quality_score, 4),
            "quality_threshold": self.quality_threshold,
            "passed": is_quality_passed
        }

        if not is_quality_passed:
            log_step("STAGE_1_QUALITY_FILTER", "FAILED", f"Scene rejected due to excessive cloud/low quality ({cloud_cover_pct}%)", stage_1_details)
            return {
                "job_id": job_id,
                "status": "REJECTED_QUALITY",
                "scene_id": scene_id,
                "success": False,
                "logs": logs,
                "error": f"Scene cloud cover ({cloud_cover_pct}%) exceeds threshold ({self.max_cloud_cover_pct}%)"
            }

        log_step("STAGE_1_QUALITY_FILTER", "PASSED", "Scene passed initial quality gating", stage_1_details)

        # -------------------------------------------------------------
        # Generate or Validate Bands Data
        # -------------------------------------------------------------
        # If bands_data is not passed directly, construct realistic synthetic sample or mock grid
        # representing typical Karnataka surface reflectance for testing
        if bands_data is None:
            log_step("DATA_INGESTION", "SYNTHESIS", "Simulating 100x100 multi-spectral surface grid for verification")
            np.random.seed(hash(scene_id) % (2**32 - 1))
            h, w = 100, 100
            
            # Realistic BOA digital numbers (Sentinel-2 L2A scale 10000)
            b02 = np.random.randint(200, 1200, size=(h, w), dtype=np.uint16)   # Blue
            b03 = np.random.randint(300, 1500, size=(h, w), dtype=np.uint16)   # Green
            b04 = np.random.randint(250, 2200, size=(h, w), dtype=np.uint16)   # Red
            b08 = np.random.randint(1500, 4800, size=(h, w), dtype=np.uint16)  # NIR
            b11 = np.random.randint(1000, 3200, size=(h // 2, w // 2), dtype=np.uint16) # SWIR1 (20m resolution)
            b12 = np.random.randint(800, 2600, size=(h // 2, w // 2), dtype=np.uint16)  # SWIR2 (20m resolution)
            
            # SCL classification band
            scl_choices = [4, 4, 4, 5, 5, 6, 7, 8, 3] # mostly vegetation, soil, water, few clouds
            scl = np.random.choice(scl_choices, size=(h // 2, w // 2)).astype(np.uint8)

            bands_data = {
                "B02": b02, "B03": b03, "B04": b04, "B08": b08,
                "B11": b11, "B12": b12, "SCL": scl
            }

        # -------------------------------------------------------------
        # STAGE 2: Spatial Alignment & Resampling
        # -------------------------------------------------------------
        log_step("STAGE_2_SPATIAL_ALIGNMENT", "RUNNING", "Harmonizing band resolutions to reference grid (10m)")
        aligned_bands = self.spatial_processor.align_bands(bands_data, reference_band="B04")
        log_step("STAGE_2_SPATIAL_ALIGNMENT", "COMPLETED", f"All bands aligned to dimensions {aligned_bands['B04'].shape}")

        # -------------------------------------------------------------
        # STAGE 3: Cloud Masking & Shadow Screening
        # -------------------------------------------------------------
        log_step("STAGE_3_CLOUD_MASKING", "RUNNING", "Executing SCL and spectral cloud/shadow screening")
        if "SCL" in aligned_bands:
            valid_mask, cloud_stats = self.cloud_masker.mask_scl(aligned_bands["SCL"])
        else:
            # Fallback radiometric
            valid_mask, cloud_stats = self.cloud_masker.spectral_cloud_mask(
                aligned_bands["B02"] / 10000.0,
                aligned_bands["B04"] / 10000.0,
                aligned_bands["B08"] / 10000.0
            )

        log_step("STAGE_3_CLOUD_MASKING", "COMPLETED", f"Masked {cloud_stats.get('masked_percentage', 0)}% non-valid pixels", cloud_stats)

        # -------------------------------------------------------------
        # STAGE 4: Reflectance Normalization
        # -------------------------------------------------------------
        log_step("STAGE_4_NORMALIZATION", "RUNNING", "Rescaling surface reflectance values to standard [0.0, 1.0]")
        norm_b02 = self.spatial_processor.normalize_reflectance(aligned_bands["B02"])
        norm_b03 = self.spatial_processor.normalize_reflectance(aligned_bands["B03"])
        norm_b04 = self.spatial_processor.normalize_reflectance(aligned_bands["B04"])
        norm_b08 = self.spatial_processor.normalize_reflectance(aligned_bands["B08"])
        norm_b11 = self.spatial_processor.normalize_reflectance(aligned_bands["B11"])

        log_step("STAGE_4_NORMALIZATION", "COMPLETED", "Bands normalized to surface reflectance BOA")

        # -------------------------------------------------------------
        # STAGE 5: Spectral Indices Computation
        # -------------------------------------------------------------
        log_step("STAGE_5_INDICES", "RUNNING", "Computing multi-spectral remote sensing indices suite (NDVI, NDWI, NDBI, BSI, EVI)")
        indices = SpectralIndicesCalculator.compute_all_indices(
            blue=norm_b02,
            green=norm_b03,
            red=norm_b04,
            nir=norm_b08,
            swir1=norm_b11
        )

        # Extract masked valid summary statistics
        valid_ndvi = indices["ndvi"][valid_mask] if np.any(valid_mask) else indices["ndvi"]
        valid_ndbi = indices["ndbi"][valid_mask] if np.any(valid_mask) else indices["ndbi"]
        valid_bsi = indices["bsi"][valid_mask] if np.any(valid_mask) else indices["bsi"]

        indices_summary = {
            "mean_ndvi": round(float(np.mean(valid_ndvi)), 4),
            "max_ndvi": round(float(np.max(valid_ndvi)), 4),
            "mean_ndbi": round(float(np.mean(valid_ndbi)), 4),
            "mean_bsi": round(float(np.mean(valid_bsi)), 4),
            "vegetation_fraction": round(float(np.mean(valid_ndvi > 0.4)), 4),
            "builtup_fraction": round(float(np.mean(valid_ndbi > 0.0)), 4)
        }

        log_step("STAGE_5_INDICES", "COMPLETED", "Computed NDVI, NDWI, NDBI, BSI, EVI indices", indices_summary)

        # -------------------------------------------------------------
        # STAGE 6: Final Clean Observation Synthesis
        # -------------------------------------------------------------
        elapsed = round(time.time() - start_time, 3)
        log_step("COMPLETION", "SUCCESS", f"Clean observation successfully produced in {elapsed}s")

        return {
            "job_id": job_id,
            "scene_id": scene_id,
            "source": source,
            "acquisition_date": acquisition_date or datetime.date.today().isoformat(),
            "status": "COMPLETED",
            "success": True,
            "elapsed_seconds": elapsed,
            "quality_assessment": stage_1_details,
            "cloud_screening": cloud_stats,
            "indices_summary": indices_summary,
            "dimensions": {
                "height": aligned_bands["B04"].shape[0],
                "width": aligned_bands["B04"].shape[1],
                "bands_processed": list(aligned_bands.keys())
            },
            "logs": logs
        }
