from abc import ABC, abstractmethod
import numpy as np
from typing import Dict, Any, List
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, jaccard_score
from app.services.lulc.constants import LULC_CLASS_NAMES

class BaseLulcClassifier(ABC):
    """
    Abstract interface for LULC machine learning models.
    """

    def __init__(self, model_name: str, version: str):
        self.model_name = model_name
        self.version = version
        self.is_trained = False
        self.metrics: Dict[str, Any] = {}

    @abstractmethod
    def fit(self, X: np.ndarray, y: np.ndarray):
        """Train the classifier."""
        pass

    @abstractmethod
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Predict integer class labels (0 to 5)."""
        pass

    @abstractmethod
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Predict posterior probability distribution across all 6 classes (N, 6)."""
        pass

    def evaluate(self, X_val: np.ndarray, y_val: np.ndarray) -> Dict[str, Any]:
        """Calculates comprehensive remote sensing validation metrics."""
        y_pred = self.predict(X_val)
        y_proba = self.predict_proba(X_val)

        acc = accuracy_score(y_val, y_pred)
        prec = precision_score(y_val, y_pred, average="weighted", zero_division=0)
        rec = recall_score(y_val, y_pred, average="weighted", zero_division=0)
        f1 = f1_score(y_val, y_pred, average="weighted", zero_division=0)
        iou = jaccard_score(y_val, y_pred, average="weighted", zero_division=0)
        cm = confusion_matrix(y_val, y_pred).tolist()

        # Per-class F1 score breakdown
        per_class_f1 = f1_score(y_val, y_pred, average=None, zero_division=0)
        per_class_metrics = {
            LULC_CLASS_NAMES[i]: round(float(per_class_f1[i]), 4)
            for i in range(len(LULC_CLASS_NAMES))
        }

        self.metrics = {
            "overall_accuracy": round(float(acc), 4),
            "precision": round(float(prec), 4),
            "recall": round(float(rec), 4),
            "f1_score": round(float(f1), 4),
            "mean_iou": round(float(iou), 4),
            "per_class_f1": per_class_metrics,
            "confusion_matrix": cm,
            "validation_samples": len(y_val)
        }
        return self.metrics
