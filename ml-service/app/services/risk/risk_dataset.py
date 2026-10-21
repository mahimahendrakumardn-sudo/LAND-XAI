"""
Phase 11: Multi-Temporal Transformation Risk Dataset Generator.
Synthesizes calibrated empirical training datasets reflecting land transformation
dynamics across Bengaluru Urban and Karnataka peri-urban corridors.
"""

import numpy as np
from typing import Tuple
from app.services.risk.constants import RISK_FEATURE_NAMES

def generate_risk_training_data(
    n_samples: int = 1200, 
    random_state: int = 42
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Generates a reproducible, calibrated training and validation dataset
    for future land transformation risk modeling.
    
    Returns:
        X_train, X_val, y_train, y_val
    """
    rng = np.random.RandomState(random_state)
    
    # 0: neighborhood_built_up_density [0, 1] - Beta distribution skewed towards mixed fringes
    f0 = rng.beta(2.0, 2.5, size=n_samples)
    
    # 1: road_corridor_proximity_score [0, 1] - Exponential decay sampling
    f1 = rng.beta(1.8, 2.2, size=n_samples)
    
    # 2: vegetation_loss_trend [0, 1] - clipped rate of NDVI loss
    f2 = rng.beta(1.5, 3.0, size=n_samples)
    
    # 3: buildup_index_trend [0, 1] - rate of NDBI increase
    f3 = rng.beta(1.4, 2.8, size=n_samples)
    
    # 4: transition_frequency [0, 1] - discrete transition count normalized
    f4 = rng.choice([0.0, 0.33, 0.67, 1.0], size=n_samples, p=[0.45, 0.30, 0.18, 0.07])
    
    # 5: historical_persistence_vulnerability [0, 1] - complement of P_persist
    f5 = rng.beta(2.0, 2.0, size=n_samples)
    
    # 6: water_buffer_proximity_score [0, 1] - proximity to lake/wetland edge
    f6 = rng.beta(1.2, 4.0, size=n_samples)
    
    # 7: current_class_vulnerability [0, 1] - discrete baseline vulnerability
    class_vuln_choices = [0.05, 0.20, 0.35, 0.55, 0.72, 0.85]
    class_probs = [0.25, 0.05, 0.15, 0.10, 0.30, 0.15]
    f7 = rng.choice(class_vuln_choices, size=n_samples, p=class_probs)
    
    X = np.column_stack([f0, f1, f2, f3, f4, f5, f6, f7])
    
    # Logistic latent log-odds of transformation within horizon T=3
    # Calibrated weights based on remote sensing land transformation literature
    intercept = -3.2
    weights = np.array([3.4, 2.6, 2.8, 2.4, 1.4, 1.2, 0.6, 1.8])
    
    noise = rng.normal(0.0, 0.35, size=n_samples)
    logits = intercept + np.dot(X, weights) + noise
    probabilities = 1.0 / (1.0 + np.exp(-logits))
    
    # Generate binary label: 1 = transformed to Built-up, 0 = remained untransformed
    y = (rng.rand(n_samples) < probabilities).astype(int)
    
    # Ensure parcels already Built-up (f7 == 0.05) cannot undergo initial transformation
    built_up_mask = (f7 == 0.05)
    y[built_up_mask] = 0
    
    # 80/20 train/val split
    split_idx = int(0.80 * n_samples)
    X_train, X_val = X[:split_idx], X[split_idx:]
    y_train, y_val = y[:split_idx], y[split_idx:]
    
    return X_train, X_val, y_train, y_val
