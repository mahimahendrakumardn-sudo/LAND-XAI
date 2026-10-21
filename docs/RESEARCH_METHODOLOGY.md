# Research Methodology: LAND-XAI

### Research Contribution
This project adheres strictly to scientific principles and clarifies its exact contribution to the field.

**What is NOT novel:**
- The use of Sentinel-2 satellite imagery.
- LULC classification using Random Forest, XGBoost, or Deep Learning.
- Basic bi-temporal change detection algorithms.
- Risk prediction mapping.
- Utilizing foundation models like Prithvi.

**What IS novel:**
- The **integrated framework** that combines multi-temporal tracking, uncertainty awareness, explainability, and self-updating pipelines.
- An **event-based transformation tracking** system that moves beyond simple pixel differences to validated semantic change events.
- An **Uncertainty Engine** that aggregates multi-source probability to distinguish genuine change from noise.

### Methodology Overview
The full pipeline flows from automated satellite data acquisition to actionable early warning alerts. Incoming data is preprocessed into a temporal data cube. Multi-model AI classifications generate probability distributions rather than flat labels. A multi-temporal change detection mechanism analyzes trajectories over time. The persistent change verification step confirms the transformation, feeding into an event engine. These events inform spatial risk models which detect hotspots and trigger early warnings, creating a continuous, self-updating loop.

### LULC Classification Approach
- **Multi-Model Approach**: Baseline classifications use Random Forest and XGBoost, with potential integration of Foundation Models (Prithvi-EO).
- **Probabilistic Outputs**: The system fundamentally tracks probability distributions across classes, allowing for granular uncertainty measurement.
- **Temporal Consistency**: Enforced using hidden Markov models or temporal smoothing to reduce spurious "flickering" between classes.

### Change Detection Methodology
- **Multi-Temporal Sequence Analysis**: Expanding beyond image-to-image comparison to trajectory analysis.
- **Change Types**: Sudden, Gradual, Seasonal, Persistent, Anomalous.
- **Persistent Change Verification**: Requires 5 criteria to be met to upgrade a potential change to a persistent transformation.

### Uncertainty Quantification
- **Model Probability**: Confidence derived directly from the classifier's output distribution.
- **Temporal Consistency**: Confidence penalized if the trajectory oscillates rapidly.
- **Spatial Consistency**: Contextual confidence based on neighborhood homogeneity.
- **Observation Quality**: Weighting based on cloud proximity and sensor view angle.
- **Model Agreement**: Cross-validation between different classification models.
- **Composite Confidence**: An aggregated score attached to every recorded event.

### Transformation Event Framework
- **Event Lifecycle**: Potential -> Verified -> Acknowledged -> Resolved/Closed.
- **Trajectory Recording**: Storing the temporal path of probabilities before and after the event.
- **Severity Calculation**: Based on class transition (e.g., Forest to Built-up is high severity).

### Risk Prediction Methodology
- **Feature Engineering**: Utilizing historical LULC rates, transition trends, spatial proximity to infrastructure, and density metrics.
- **Model Comparison Framework**: Evaluating Random Forest vs. XGBoost (and potential temporal models) for risk prediction accuracy.
- **Prediction vs. Certainty Distinction**: Risk maps clearly delineate areas of high vulnerability versus areas of high confidence.

### Validation Framework
- **LULC Validation**: Assessed via Accuracy, Precision, Recall, F1 Score, IoU, and complete confusion matrices.
- **Change Detection**: Evaluated using precision, recall, False Positives (FP), False Negatives (FN), and temporal consistency metrics.
- **Risk Prediction**: Assessed via Precision, Recall, F1, and Receiver Operating Characteristic - Area Under Curve (ROC-AUC).
- **Time-Based Splits**:
  - Model A: Train 2022-2024 → Predict 2025 → Validate.
  - Model B: Train 2022-2025 → Predict 2026 → Validate.

### Ethical Considerations
- **No Fabrication**: The system and any AI assistants will never fabricate results or fill missing data with synthetic assumptions without explicit notation.
- **Transparency**: Clear labeling distinguishing demonstration data from real operational data.
- **Uncertainty Reporting**: Uncertainty metrics are always exposed alongside predictions.

### Multi-Temporal Alert & SMS Notification Methodology (Module 19)
- **Multi-Temporal Evidence Gating**: Alerts are strictly generated from verified trajectories (requiring minimum persistence count and observation count thresholds) rather than bi-temporal image differences.
- **Geographic Proximity Optimization**: Recipients are matched using the great-circle Haversine formula based on their base jurisdiction and authorized alert specialties.
- **Safe Development Simulation**: A pluggable SMS abstraction isolates development and testing (`MockSmsProvider`) from carrier network dispatch, preventing unauthorized message broadcasting.
- **Alert Fingerprinting**: Deduplication hashes ensure operational authorities are not inundated with repetitive notifications for recurring observation cycles over known active transformations.
- **No Overclaiming**: Acknowledging the limitations of 10m resolution imagery for micro-scale changes.
