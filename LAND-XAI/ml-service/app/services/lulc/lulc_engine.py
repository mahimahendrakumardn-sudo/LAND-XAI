import logging
import datetime
import numpy as np
from typing import Dict, Any, List, Optional, Tuple

from app.services.lulc.constants import (
    LULC_CLASSES,
    LULC_CLASS_NAMES,
    LULC_ID_TO_CLASS,
    LULC_ID_TO_COLOR,
    FEATURE_NAMES
)
from app.services.lulc.spectral_dataset import generate_benchmark_training_data
from app.services.lulc.models.random_forest import LulcRandomForest
from app.services.lulc.models.xgboost_model import LulcXGBoost
from app.services.lulc.models.prithvi_model import LulcPrithviEO

logger = logging.getLogger(__name__)

class LulcEngine:
    """
    Module 4 — AI LULC Classification Engine.
    Manages multi-model training, model versioning, feature extraction,
    discrete class categorization, and full 6-class posterior probability distributions.
    """

    def __init__(self):
        self.models: Dict[str, Any] = {
            "random_forest": LulcRandomForest(),
            "xgboost": LulcXGBoost(),
            "prithvi_eo": LulcPrithviEO()
        }
        self.active_model_name = "random_forest"
        self._predictions_history: List[Dict[str, Any]] = []
        
        # Train and validate models on initialization
        self.train_and_calibrate_models()

    def train_and_calibrate_models(self):
        """Trains and validates all registered models on the Karnataka Sentinel-2 benchmark dataset."""
        logger.info("Calibrating LULC classifiers on Karnataka Sentinel-2 BOA spectral benchmark...")
        X_train, X_val, y_train, y_val = generate_benchmark_training_data(n_samples_per_class=200)

        for name, model in self.models.items():
            model.fit(X_train, y_train)
            metrics = model.evaluate(X_val, y_val)
            logger.info(f"Model [{name}] calibrated: Overall Accuracy={metrics['overall_accuracy']}, F1={metrics['f1_score']}")

    def get_models_info(self) -> List[Dict[str, Any]]:
        """Returns metadata, status, version, and performance metrics for all available models."""
        info_list = []
        for name, model in self.models.items():
            info_list.append({
                "model_name": name,
                "version": model.version,
                "model_type": "baseline" if "rf" in model.version or "xgb" in model.version else "foundation_model",
                "is_trained": model.is_trained,
                "is_active": (name == self.active_model_name),
                "metrics": model.metrics
            })
        return info_list

    def set_active_model(self, model_name: str) -> bool:
        """Sets the active model used for subsequent classifications."""
        if model_name in self.models:
            self.active_model_name = model_name
            return True
        return False

    def predict_features(
        self,
        features: List[float],
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Infers LULC class and full 6-class probability distribution for a single 12-feature vector.
        """
        model_key = model_name or self.active_model_name
        model = self.models.get(model_key, self.models["random_forest"])

        x_arr = np.array([features], dtype=np.float32)
        pred_label_id = int(model.predict(x_arr)[0])
        probas = model.predict_proba(x_arr)[0]

        # Calculate Shannon entropy as uncertainty metric (higher = more uncertain)
        entropy = -float(np.sum(probas * np.log2(probas + 1e-7)))
        confidence = float(probas[pred_label_id])

        probabilities_dict = {
            LULC_CLASS_NAMES[i]: round(float(probas[i]), 4)
            for i in range(len(LULC_CLASS_NAMES))
        }

        result = {
            "predicted_class": LULC_ID_TO_CLASS[pred_label_id],
            "class_id": pred_label_id,
            "color": LULC_ID_TO_COLOR[pred_label_id],
            "confidence": round(confidence, 4),
            "uncertainty_entropy": round(entropy, 4),
            "model_used": model_key,
            "model_version": model.version,
            "probabilities": probabilities_dict
        }
        return result

    def classify_spatial_unit(
        self,
        location_id: str,
        spectral_values: Dict[str, float],
        coordinates: Optional[List[float]] = None,
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Classifies a spatial unit based on its dictionary of spectral reflectance & indices.
        """
        # Vectorize in order of FEATURE_NAMES
        feats = []
        for fn in FEATURE_NAMES:
            feats.append(float(spectral_values.get(fn, 0.15)))

        res = self.predict_features(feats, model_name=model_name)
        res["location_id"] = location_id
        res["coordinates"] = coordinates
        res["timestamp"] = datetime.datetime.utcnow().isoformat() + "Z"

        self._predictions_history.append(res)
        return res

    def classify_scene_raster(
        self,
        scene_id: str,
        grid_size: int = 20,
        model_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Simulates multi-spectral pixel classification across a 2D spatial grid (e.g. 20x20 pixels = 400 points)
        and computes class distribution percentages.
        """
        model_key = model_name or self.active_model_name
        rng = np.random.RandomState(abs(hash(scene_id)) % (2**31 - 1))

        # Generate realistic spatial grid with spatial continuity
        total_pixels = grid_size * grid_size
        class_counts = {name: 0 for name in LULC_CLASS_NAMES}
        pixel_results = []

        # Synthetic feature matrix
        x_grid = []
        for r in range(grid_size):
            row_items = []
            for c in range(grid_size):
                # Smooth regional bias
                bias = (r + c) / (2.0 * grid_size)
                if bias < 0.3:
                    # Urban / built-up cluster
                    f = [0.12, 0.14, 0.18, 0.22, 0.32, 0.25, 0.10, -0.22, 0.18, 0.05, 0.12, -0.40]
                elif bias < 0.6:
                    # Agriculture / cropland
                    f = [0.04, 0.08, 0.05, 0.45, 0.16, 0.09, 0.65, -0.40, -0.45, -0.30, 0.58, -0.35]
                elif bias < 0.8:
                    # Forest / Vegetation
                    f = [0.03, 0.06, 0.03, 0.58, 0.12, 0.06, 0.78, -0.55, -0.62, -0.45, 0.72, -0.45]
                else:
                    # Water / lake
                    f = [0.06, 0.08, 0.04, 0.02, 0.01, 0.005, -0.35, 0.45, -0.25, -0.20, -0.15, 0.62]
                
                # Add slight sensor noise
                f = [val + rng.normal(0, 0.02) for val in f]
                x_grid.append(f)

        x_arr = np.array(x_grid, dtype=np.float32)
        model = self.models.get(model_key, self.models["random_forest"])
        preds = model.predict(x_arr)
        probas = model.predict_proba(x_arr)

        for p_idx, pred_id in enumerate(preds):
            c_name = LULC_ID_TO_CLASS[pred_id]
            class_counts[c_name] += 1

        # Class distribution breakdown
        distribution = []
        for name in LULC_CLASS_NAMES:
            cnt = class_counts[name]
            pct = round((cnt / total_pixels) * 100.0, 2)
            cid = LULC_CLASSES[LULC_CLASS_NAMES.index(name)]["id"]
            distribution.append({
                "class_id": cid,
                "name": name,
                "color": LULC_ID_TO_COLOR[cid],
                "pixel_count": cnt,
                "percentage": pct
            })

        mean_confidence = float(np.mean(np.max(probas, axis=1)))

        return {
            "scene_id": scene_id,
            "model_used": model_key,
            "grid_dimensions": {"rows": grid_size, "cols": grid_size, "total_pixels": total_pixels},
            "mean_confidence": round(mean_confidence, 4),
            "distribution": distribution,
            "generated_at": datetime.datetime.utcnow().isoformat() + "Z"
        }
