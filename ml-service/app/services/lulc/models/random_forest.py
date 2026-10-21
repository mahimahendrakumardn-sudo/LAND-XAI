import numpy as np
from sklearn.ensemble import RandomForestClassifier
from app.services.lulc.models.base_model import BaseLulcClassifier

class LulcRandomForest(BaseLulcClassifier):
    """
    Baseline Random Forest LULC Classifier.
    Uses balanced ensemble of decision trees with multi-spectral feature bagging.
    """

    def __init__(self, n_estimators: int = 100, max_depth: int = 14, random_state: int = 42):
        super().__init__(model_name="random_forest", version="rf_v1.0")
        self.clf = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            class_weight="balanced",
            random_state=random_state,
            n_jobs=-1
        )

    def fit(self, X: np.ndarray, y: np.ndarray):
        self.clf.fit(X, y)
        self.is_trained = True
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.clf.predict(X)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        probas = self.clf.predict_proba(X)
        # Ensure exact 6-class matrix even if a batch misses a rare class
        if probas.shape[1] == 6:
            return probas
        full_probas = np.zeros((len(X), 6), dtype=np.float32)
        for idx, cls_id in enumerate(self.clf.classes_):
            full_probas[:, cls_id] = probas[:, idx]
        return full_probas
