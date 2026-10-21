import logging
import numpy as np
from typing import Dict, Any, Tuple, Optional

logger = logging.getLogger(__name__)

# Sentinel-2 Scene Classification Layer (SCL) definitions
SCL_CLASSES = {
    0: "NO_DATA",
    1: "SATURATED_OR_DEFECTIVE",
    2: "DARK_AREA_PIXELS",
    3: "CLOUD_SHADOWS",
    4: "VEGETATION",
    5: "NOT_VEGETATED",
    6: "WATER",
    7: "UNCLASSIFIED",
    8: "CLOUD_MEDIUM_PROBABILITY",
    9: "CLOUD_HIGH_PROBABILITY",
    10: "THIN_CIRRUS",
    11: "SNOW_ICE"
}

# Default invalid/masked classes:
# 3: Cloud shadow, 8: Medium cloud, 9: High cloud, 10: Cirrus, 1: Defective, 0: No data
INVALID_SCL_CLASSES = {0, 1, 3, 8, 9, 10}

class CloudMaskingEngine:
    """
    Handles cloud detection, cloud-shadow screening, and radiometric quality masking.
    Supports both Sentinel-2 Scene Classification Layer (SCL) and spectral threshold methods.
    """

    def __init__(self, invalid_classes: Optional[set] = None):
        self.invalid_classes = invalid_classes or INVALID_SCL_CLASSES

    def mask_scl(self, scl_array: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Creates a boolean valid mask from the Sentinel-2 SCL array.
        Returns:
            valid_mask: np.ndarray (bool) where True = clear/valid surface, False = cloud/shadow/invalid.
            stats: Dict with pixel counts and percentages.
        """
        total_pixels = scl_array.size
        if total_pixels == 0:
            return np.array([], dtype=bool), {"valid_ratio": 0.0}

        # Build mask
        invalid_mask = np.isin(scl_array, list(self.invalid_classes))
        valid_mask = ~invalid_mask

        valid_count = int(np.sum(valid_mask))
        cloud_shadow_count = int(np.sum(scl_array == 3))
        cloud_med_count = int(np.sum(scl_array == 8))
        cloud_high_count = int(np.sum(scl_array == 9))
        cirrus_count = int(np.sum(scl_array == 10))
        total_cloud_shadow = cloud_shadow_count + cloud_med_count + cloud_high_count + cirrus_count

        stats = {
            "total_pixels": total_pixels,
            "valid_pixels": valid_count,
            "valid_ratio": round(valid_count / total_pixels, 4),
            "cloud_pixels": cloud_med_count + cloud_high_count,
            "cloud_shadow_pixels": cloud_shadow_count,
            "cirrus_pixels": cirrus_count,
            "cloud_cover_ratio": round(total_cloud_shadow / total_pixels, 4),
            "masked_percentage": round((1.0 - (valid_count / total_pixels)) * 100.0, 2)
        }

        return valid_mask, stats

    def spectral_cloud_mask(
        self,
        blue: np.ndarray,
        red: np.ndarray,
        nir: np.ndarray,
        swir: Optional[np.ndarray] = None,
        blue_threshold: float = 0.20,
        ndsi_threshold: float = 0.4
    ) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Fallback radiometric cloud & shadow detector when SCL band is unavailable.
        Uses bright surface reflectance in Blue & SWIR shadow test.
        """
        total_pixels = blue.size
        # High blue reflectance indicates clouds
        cloud_mask = blue > blue_threshold
        
        # Shadows typically exhibit very low NIR and Red
        shadow_mask = (nir < 0.08) & (red < 0.05) & (blue < 0.08)

        invalid_mask = cloud_mask | shadow_mask
        valid_mask = ~invalid_mask

        stats = {
            "total_pixels": total_pixels,
            "valid_pixels": int(np.sum(valid_mask)),
            "valid_ratio": round(float(np.sum(valid_mask)) / total_pixels, 4),
            "cloud_detected": int(np.sum(cloud_mask)),
            "shadow_detected": int(np.sum(shadow_mask)),
            "method": "spectral_radiometric_threshold"
        }

        return valid_mask, stats
