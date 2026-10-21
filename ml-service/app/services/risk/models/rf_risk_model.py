"""
Phase 11: Random Forest Transformation Risk Classifier.
Model identifier: risk_rf_v1.0
"""

import numpy as np
from typing import Dict, Any
from sklearn.ensemble import RandomForestClassifier
from app.services.risk.models.base_risk_model import BaseRiskModel

class RandomForestRiskModel(BaseRiskModel):
    def __init__(self):
        super().__init__(model_name="random_forest", version="risk_rf_v1.0")
        self.clf = RandomForestClassifier(
            n_estimators=100,
            max_depth=6,
            min_samples_split=4,
            min_samples_leaf=2,
            random_state=42,
            class_weight="balanced"
        )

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
        importances = self.clf.feature_importances_
        return {
            name: round(float(imp), 4)
            for name, imp in zip(self.feature_names, importances)
        }
