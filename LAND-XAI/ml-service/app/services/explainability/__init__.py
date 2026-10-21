"""Phase 13: Explainability package."""
from app.services.explainability.shap_engine import ShapleyExplainer
from app.services.explainability.counterfactual import CounterfactualEngine
from app.services.explainability.narrative import generate_scientific_narrative

__all__ = ["ShapleyExplainer", "CounterfactualEngine", "generate_scientific_narrative"]
