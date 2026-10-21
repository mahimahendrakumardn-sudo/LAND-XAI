import logging
from typing import Dict, Any, List, Optional
from app.services.lulc.lulc_engine import LulcEngine
from app.services.lulc.constants import LULC_CLASSES, FEATURE_NAMES

logger = logging.getLogger(__name__)

class LulcService:
    """
    Module 4 — AI LULC Classification and Uncertainty Service.
    Wraps LulcEngine to provide multi-model inference, probability distributions,
    Shannon entropy uncertainty quantification, and scene raster aggregation.
    """
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(LulcService, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        logger.info("Initializing LulcService singleton with calibrated LulcEngine...")
        self.engine = LulcEngine()
        self._initialized = True

    def get_classes(self) -> List[Dict[str, Any]]:
        """Returns the official 6-class LULC scheme with colors and descriptions."""
        return LULC_CLASSES

    def get_features(self) -> List[Dict[str, str]]:
        """Returns metadata for the 12 multi-spectral features and indices."""
        feature_metadata = [
            {"name": "blue", "description": "Sentinel-2 Band 2 (490 nm) Blue surface reflectance"},
            {"name": "green", "description": "Sentinel-2 Band 3 (560 nm) Green surface reflectance"},
            {"name": "red", "description": "Sentinel-2 Band 4 (665 nm) Red surface reflectance"},
            {"name": "nir", "description": "Sentinel-2 Band 8 (842 nm) Near-Infrared reflectance"},
            {"name": "swir1", "description": "Sentinel-2 Band 11 (1610 nm) Short-Wave Infrared-1"},
            {"name": "swir2", "description": "Sentinel-2 Band 12 (2190 nm) Short-Wave Infrared-2"},
            {"name": "ndvi", "description": "Normalized Difference Vegetation Index (NIR - Red) / (NIR + Red)"},
            {"name": "ndwi", "description": "Normalized Difference Water Index (Green - NIR) / (Green + NIR)"},
            {"name": "ndbi", "description": "Normalized Difference Built-up Index (SWIR1 - NIR) / (SWIR1 + NIR)"},
            {"name": "bsi", "description": "Bare Soil Index ((SWIR1 + Red) - (NIR + Blue)) / ((SWIR1 + Red) + (NIR + Blue))"},
            {"name": "evi", "description": "Enhanced Vegetation Index 2.5 * (NIR - Red) / (NIR + 6*Red - 7.5*Blue + 1)"},
            {"name": "mndwi", "description": "Modified NDWI (Green - SWIR1) / (Green + SWIR1)"}
        ]
        return feature_metadata

    def get_models(self) -> List[Dict[str, Any]]:
        """Returns list of all calibrated models, versioning, status, and accuracy metrics."""
        return self.engine.get_models_info()

    def set_active_model(self, model_name: str) -> bool:
        """Sets the active model used for default inferences."""
        return self.engine.set_active_model(model_name)

    def classify_point(self, features: List[float], model_name: Optional[str] = None) -> Dict[str, Any]:
        """Classifies a single 12-feature vector and returns class, probabilities, and entropy."""
        return self.engine.predict_features(features, model_name=model_name)

    def classify_spatial_unit(
        self,
        location_id: str,
        spectral_values: Dict[str, float],
        coordinates: Optional[List[float]] = None,
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Classifies a named spatial unit (e.g. observation station)."""
        return self.engine.classify_spatial_unit(
            location_id=location_id,
            spectral_values=spectral_values,
            coordinates=coordinates,
            model_name=model_name
        )

    def classify_scene(
        self,
        scene_id: str,
        grid_size: int = 20,
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Performs simulated multi-spectral pixel raster classification for an entire scene."""
        return self.engine.classify_scene_raster(
            scene_id=scene_id,
            grid_size=grid_size,
            model_name=model_name
        )

    def get_benchmark_metrics(self) -> Dict[str, Any]:
        """Returns full multi-model performance validation across the Karnataka benchmark dataset."""
        return {
            "dataset": "Karnataka Sentinel-2 BOA Surface Reflectance Benchmark",
            "evaluation_timestamp": self.engine.models["random_forest"].metrics.get("validation_samples"),
            "classes": [c["name"] for c in LULC_CLASSES],
            "models": {name: model.metrics for name, model in self.engine.models.items()}
        }
