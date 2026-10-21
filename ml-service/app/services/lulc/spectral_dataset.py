import numpy as np
from typing import Tuple, Dict, Any, List
from app.services.lulc.constants import FEATURE_NAMES, LULC_CLASS_NAMES

def generate_benchmark_training_data(
    n_samples_per_class: int = 200,
    random_state: int = 42
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Generates realistic, physically-sound remote sensing training datasets
    derived from Karnataka Sentinel-2 BOA surface reflectance benchmarks.
    Returns:
        X_train, X_val, y_train, y_val
    """
    rng = np.random.RandomState(random_state)
    features_list = []
    labels_list = []

    # Class 0: Built-up (Concrete, asphalt, brick, roofs)
    # High SWIR, high Red/Blue, low NIR, positive NDBI
    for _ in range(n_samples_per_class):
        blue = rng.uniform(0.08, 0.18)
        green = rng.uniform(0.10, 0.20)
        red = rng.uniform(0.12, 0.25)
        nir = rng.uniform(0.15, 0.28)
        swir1 = rng.uniform(0.22, 0.38)
        swir2 = rng.uniform(0.18, 0.32)
        ndvi = (nir - red) / (nir + red + 1e-6)
        ndwi = (green - nir) / (green + nir + 1e-6)
        ndbi = (swir1 - nir) / (swir1 + nir + 1e-6)
        bsi = ((swir1 + red) - (nir + blue)) / ((swir1 + red) + (nir + blue) + 1e-6)
        evi = 2.5 * ((nir - red) / (nir + 6.0 * red - 7.5 * blue + 1.0 + 1e-6))
        mndwi = (green - swir1) / (green + swir1 + 1e-6)
        features_list.append([blue, green, red, nir, swir1, swir2, ndvi, ndwi, ndbi, bsi, evi, mndwi])
        labels_list.append(0)

    # Class 1: Cropland (Cultivated vegetation, irrigated or rainfed)
    # High green/red absorption, high NIR reflectance, high NDVI (0.45 - 0.75)
    for _ in range(n_samples_per_class):
        blue = rng.uniform(0.02, 0.06)
        green = rng.uniform(0.04, 0.10)
        red = rng.uniform(0.03, 0.08)
        nir = rng.uniform(0.30, 0.55)
        swir1 = rng.uniform(0.10, 0.22)
        swir2 = rng.uniform(0.05, 0.14)
        ndvi = (nir - red) / (nir + red + 1e-6)
        ndwi = (green - nir) / (green + nir + 1e-6)
        ndbi = (swir1 - nir) / (swir1 + nir + 1e-6)
        bsi = ((swir1 + red) - (nir + blue)) / ((swir1 + red) + (nir + blue) + 1e-6)
        evi = 2.5 * ((nir - red) / (nir + 6.0 * red - 7.5 * blue + 1.0 + 1e-6))
        mndwi = (green - swir1) / (green + swir1 + 1e-6)
        features_list.append([blue, green, red, nir, swir1, swir2, ndvi, ndwi, ndbi, bsi, evi, mndwi])
        labels_list.append(1)

    # Class 2: Tree/Forest (Dense canopy, Western Ghats, Bannerghatta)
    # Strongest NIR, highest NDVI (> 0.65), lowest Red/Blue
    for _ in range(n_samples_per_class):
        blue = rng.uniform(0.015, 0.04)
        green = rng.uniform(0.03, 0.07)
        red = rng.uniform(0.02, 0.05)
        nir = rng.uniform(0.40, 0.68)
        swir1 = rng.uniform(0.08, 0.16)
        swir2 = rng.uniform(0.03, 0.09)
        ndvi = (nir - red) / (nir + red + 1e-6)
        ndwi = (green - nir) / (green + nir + 1e-6)
        ndbi = (swir1 - nir) / (swir1 + nir + 1e-6)
        bsi = ((swir1 + red) - (nir + blue)) / ((swir1 + red) + (nir + blue) + 1e-6)
        evi = 2.5 * ((nir - red) / (nir + 6.0 * red - 7.5 * blue + 1.0 + 1e-6))
        mndwi = (green - swir1) / (green + swir1 + 1e-6)
        features_list.append([blue, green, red, nir, swir1, swir2, ndvi, ndwi, ndbi, bsi, evi, mndwi])
        labels_list.append(2)

    # Class 3: Grassland (Short vegetation, scrub, open savannah)
    # Moderate NIR (0.22 - 0.38), moderate NDVI (0.30 - 0.50)
    for _ in range(n_samples_per_class):
        blue = rng.uniform(0.04, 0.09)
        green = rng.uniform(0.06, 0.12)
        red = rng.uniform(0.06, 0.14)
        nir = rng.uniform(0.22, 0.38)
        swir1 = rng.uniform(0.15, 0.26)
        swir2 = rng.uniform(0.10, 0.18)
        ndvi = (nir - red) / (nir + red + 1e-6)
        ndwi = (green - nir) / (green + nir + 1e-6)
        ndbi = (swir1 - nir) / (swir1 + nir + 1e-6)
        bsi = ((swir1 + red) - (nir + blue)) / ((swir1 + red) + (nir + blue) + 1e-6)
        evi = 2.5 * ((nir - red) / (nir + 6.0 * red - 7.5 * blue + 1.0 + 1e-6))
        mndwi = (green - swir1) / (green + swir1 + 1e-6)
        features_list.append([blue, green, red, nir, swir1, swir2, ndvi, ndwi, ndbi, bsi, evi, mndwi])
        labels_list.append(3)

    # Class 4: Water (Lakes, reservoirs, wetlands, rivers)
    # Strong absorption across NIR & SWIR, high NDWI, negative NDVI
    for _ in range(n_samples_per_class):
        blue = rng.uniform(0.04, 0.10)
        green = rng.uniform(0.05, 0.12)
        red = rng.uniform(0.02, 0.06)
        nir = rng.uniform(0.01, 0.04)
        swir1 = rng.uniform(0.005, 0.03)
        swir2 = rng.uniform(0.002, 0.02)
        ndvi = (nir - red) / (nir + red + 1e-6)
        ndwi = (green - nir) / (green + nir + 1e-6)
        ndbi = (swir1 - nir) / (swir1 + nir + 1e-6)
        bsi = ((swir1 + red) - (nir + blue)) / ((swir1 + red) + (nir + blue) + 1e-6)
        evi = 2.5 * ((nir - red) / (nir + 6.0 * red - 7.5 * blue + 1.0 + 1e-6))
        mndwi = (green - swir1) / (green + swir1 + 1e-6)
        features_list.append([blue, green, red, nir, swir1, swir2, ndvi, ndwi, ndbi, bsi, evi, mndwi])
        labels_list.append(4)

    # Class 5: Bare/Sparse land (Exposed soil, construction clearing, fallow)
    # High SWIR, high Red, positive BSI, low NDVI (< 0.20)
    for _ in range(n_samples_per_class):
        blue = rng.uniform(0.08, 0.16)
        green = rng.uniform(0.12, 0.22)
        red = rng.uniform(0.16, 0.32)
        nir = rng.uniform(0.18, 0.30)
        swir1 = rng.uniform(0.28, 0.45)
        swir2 = rng.uniform(0.22, 0.38)
        ndvi = (nir - red) / (nir + red + 1e-6)
        ndwi = (green - nir) / (green + nir + 1e-6)
        ndbi = (swir1 - nir) / (swir1 + nir + 1e-6)
        bsi = ((swir1 + red) - (nir + blue)) / ((swir1 + red) + (nir + blue) + 1e-6)
        evi = 2.5 * ((nir - red) / (nir + 6.0 * red - 7.5 * blue + 1.0 + 1e-6))
        mndwi = (green - swir1) / (green + swir1 + 1e-6)
        features_list.append([blue, green, red, nir, swir1, swir2, ndvi, ndwi, ndbi, bsi, evi, mndwi])
        labels_list.append(5)

    X = np.array(features_list, dtype=np.float32)
    y = np.array(labels_list, dtype=np.int64)

    # Shuffle
    indices = rng.permutation(len(X))
    X = X[indices]
    y = y[indices]

    # 80/20 train/validation split
    split_idx = int(0.80 * len(X))
    X_train, X_val = X[:split_idx], X[split_idx:]
    y_train, y_val = y[:split_idx], y[split_idx:]

    return X_train, X_val, y_train, y_val
