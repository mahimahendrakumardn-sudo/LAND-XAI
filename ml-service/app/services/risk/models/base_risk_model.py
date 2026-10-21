"""
Abstract Base Class for Transformation Risk Prediction Models.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, brier_score_loss
from app.services.risk.constants import RISK_FEATURE_NAMES

class BaseRiskModel(ABC):
    def __init__(self, model_name: str, version: str):
        self.model_name = model_name
        self.version = version
        self.is_trained: bool = False
        self.metrics: Dict[str, float] = {}
        self.feature_names = RISK_FEATURE_NAMES

    @abstractmethod
    def fit(self, X: np.ndarray, y: np.ndarray) -> None:
        pass

    @abstractmethod
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Returns N x 2 array of probabilities [P(stable), P(transformed)]."""
        pass

    def predict(self, X: np.ndarray, threshold: float = 0.5) -> np.ndarray:
        probas = self.predict_proba(X)
        return (probas[:, 1] >= threshold).astype(int)

    def evaluate(self, X_val: np.ndarray, y_val: np.ndarray) -> Dict[str, float]:
        """Calculates standardized validation metrics."""
        probas = self.predict_proba(X_val)
        y_prob = probas[:, 1]
        y_pred = (y_prob >= 0.5).astype(int)

        acc = float(accuracy_score(y_val, y_pred))
        prec = float(precision_score(y_val, y_pred, zero_division=0))
        rec = float(recall_score(y_val, y_pred, zero_division=0))
        f1 = float(f1_score(y_val, y_pred, zero_division=0))
        
        try:
            auc = float(roc_auc_score(y_val, y_prob))
        except Exception:
            auc = 0.5
            
        brier = float(brier_score_loss(y_val, y_prob))

        self.metrics = {
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4),
            "roc_auc": round(auc, 4),
            "brier_score": round(brier, 4)
        }
        return self.metrics

    @abstractmethod
    def get_feature_importances(self) -> Dict[str, float]:
        pass
