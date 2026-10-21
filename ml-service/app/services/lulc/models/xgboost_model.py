import logging
import numpy as np
from app.services.lulc.models.base_model import BaseLulcClassifier

logger = logging.getLogger(__name__)

class LulcXGBoost(BaseLulcClassifier):
    """
    Baseline XGBoost / Gradient-Boosted Decision Trees LULC Classifier.
    Employs histogram-based gradient boosting for fast, robust remote sensing classification.
    """

    def __init__(self, max_iter: int = 120, max_depth: int = 8, learning_rate: float = 0.08, random_state: int = 42):
        super().__init__(model_name="xgboost", version="xgb_v1.0")
        
        # Check if native xgboost is available; otherwise use scikit-learn HistGradientBoosting
        self.use_native_xgb = False
        try:
            import xgboost as xgb
            self.clf = xgb.XGBClassifier(
                n_estimators=max_iter,
                max_depth=max_depth,
                learning_rate=learning_rate,
                objective="multi:softprob",
                num_class=6,
                random_state=random_state,
                eval_metric="mlogloss"
            )
            self.use_native_xgb = True
            logger.info("Using native XGBoost engine for LULC classification.")
        except ImportError:
            from sklearn.ensemble import HistGradientBoostingClassifier
            self.clf = HistGradientBoostingClassifier(
                max_iter=max_iter,
                max_depth=max_depth,
                learning_rate=learning_rate,
                random_state=random_state
            )
            logger.info("Using Scikit-Learn HistGradientBoostingClassifier for LULC classification.")

    def fit(self, X: np.ndarray, y: np.ndarray):
        self.clf.fit(X, y)
        self.is_trained = True
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.clf.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        probas = self.clf.predict_proba(X)
        if probas.shape[1] == 6:
            return probas
        full_probas = np.zeros((len(X), 6), dtype=np.float32)
        classes = getattr(self.clf, "classes_", range(probas.shape[1]))
        for idx, cls_id in enumerate(classes):
            if cls_id < 6:
                full_probas[:, cls_id] = probas[:, idx]
        return full_probas
