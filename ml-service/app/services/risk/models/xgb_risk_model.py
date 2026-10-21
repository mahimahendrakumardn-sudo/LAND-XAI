"""
Phase 11: XGBoost / Gradient-Boosted Transformation Risk Classifier.
Model identifier: risk_xgb_v1.0
"""

import logging
import numpy as np
from typing import Dict, Any
from app.services.risk.models.base_risk_model import BaseRiskModel

logger = logging.getLogger(__name__)

class XGBoostRiskModel(BaseRiskModel):
    def __init__(self):
        super().__init__(model_name="xgboost", version="risk_xgb_v1.0")
        self.use_native_xgb = False
        try:
            from xgboost import XGBClassifier
            self.clf = XGBClassifier(
                n_estimators=100,
                max_depth=4,
                learning_rate=0.08,
                subsample=0.85,
                colsample_bytree=0.85,
                eval_metric="logloss",
                random_state=42
            )
            self.use_native_xgb = True
            logger.info("Using native XGBoost engine for risk prediction.")
        except ImportError:
            from sklearn.ensemble import GradientBoostingClassifier
            self.clf = GradientBoostingClassifier(
                n_estimators=100,
                max_depth=4,
                learning_rate=0.08,
                subsample=0.85,
                random_state=42
            )
            logger.info("Using Scikit-Learn GradientBoostingClassifier for risk prediction fallback.")

    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        self.clf.fit(X, y)
        self.is_trained = True

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if not self.is_trained:
            raise RuntimeError(f"Model {self.version} has not been trained.")
        return self.clf.predict_proba(X)

    def get_feature_importances(self) -> Dict[str, float]:
        if not self.is_trained:
            return {}
        importances = getattr(self.clf, "feature_importances_", None)
        if importances is None:
            return {name: 0.125 for name in self.feature_names}
        return {
            name: round(float(imp), 4)
            for name, imp in zip(self.feature_names, importances)
        }
