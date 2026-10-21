import numpy as np
from typing import Dict

def safe_normalized_difference(b1: np.ndarray, b2: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    """Computes (b1 - b2) / (b1 + b2) safely without division by zero or NaN explosion."""
    denom = b1 + b2
    denom_safe = np.where(np.abs(denom) < eps, eps, denom)
    diff = (b1 - b2) / denom_safe
    # Clip to valid mathematical index bounds [-1.0, 1.0]
    return np.clip(diff, -1.0, 1.0)

class SpectralIndicesCalculator:
    """
    Computes key multi-spectral remote sensing indices essential for
    vegetation, built-up, bare soil, and moisture analysis.
    """

    @staticmethod
    def compute_ndvi(nir: np.ndarray, red: np.ndarray) -> np.ndarray:
        """Normalized Difference Vegetation Index: (NIR - Red) / (NIR + Red)"""
        return safe_normalized_difference(nir, red)

    @staticmethod
    def compute_ndwi(green: np.ndarray, nir: np.ndarray) -> np.ndarray:
        """Normalized Difference Water Index (McFeeters): (Green - NIR) / (Green + NIR)"""
        return safe_normalized_difference(green, nir)

    @staticmethod
    def compute_mndwi(green: np.ndarray, swir1: np.ndarray) -> np.ndarray:
        """Modified Normalized Difference Water Index (Xu): (Green - SWIR1) / (Green + SWIR1)"""
        return safe_normalized_difference(green, swir1)

    @staticmethod
    def compute_ndbi(swir1: np.ndarray, nir: np.ndarray) -> np.ndarray:
        """Normalized Difference Built-up Index: (SWIR1 - NIR) / (SWIR1 + NIR)"""
        return safe_normalized_difference(swir1, nir)

    @staticmethod
    def compute_bsi(blue: np.ndarray, red: np.ndarray, nir: np.ndarray, swir1: np.ndarray) -> np.ndarray:
        """
        Bare Soil Index:
        BSI = [ (SWIR1 + Red) - (NIR + Blue) ] / [ (SWIR1 + Red) + (NIR + Blue) ]
        """
        term1 = swir1 + red
        term2 = nir + blue
        return safe_normalized_difference(term1, term2)

    @staticmethod
    def compute_evi(nir: np.ndarray, red: np.ndarray, blue: np.ndarray, G: float = 2.5, C1: float = 6.0, C2: float = 7.5, L: float = 1.0) -> np.ndarray:
        """
        Enhanced Vegetation Index:
        EVI = G * ((NIR - Red) / (NIR + C1 * Red - C2 * Blue + L))
        """
        denom = nir + C1 * red - C2 * blue + L
        denom_safe = np.where(np.abs(denom) < 1e-6, 1e-6, denom)
        evi = G * ((nir - red) / denom_safe)
        return np.clip(evi, -1.0, 1.0)

    @classmethod
    def compute_all_indices(cls, blue: np.ndarray, green: np.ndarray, red: np.ndarray, nir: np.ndarray, swir1: np.ndarray) -> Dict[str, np.ndarray]:
        """Calculates standard remote sensing index suite."""
        return {
            "ndvi": cls.compute_ndvi(nir, red),
            "ndwi": cls.compute_ndwi(green, nir),
            "mndwi": cls.compute_mndwi(green, swir1),
            "ndbi": cls.compute_ndbi(swir1, nir),
            "bsi": cls.compute_bsi(blue, red, nir, swir1),
            "evi": cls.compute_evi(nir, red, blue)
        }
