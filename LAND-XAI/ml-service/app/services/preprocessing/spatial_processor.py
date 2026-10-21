import logging
import numpy as np
from typing import Dict, Any, List, Tuple, Optional
from scipy.ndimage import zoom

logger = logging.getLogger(__name__)

class SpatialProcessor:
    """
    Handles band resampling (e.g. 20m SWIR to 10m VNIR resolution),
    surface reflectance scaling, bounding box clipping, and raster alignment.
    """

    DEFAULT_SCALE_FACTOR = 10000.0  # Sentinel-2 L2A BOA reflectance quantification value

    @staticmethod
    def normalize_reflectance(band_data: np.ndarray, scale_factor: float = DEFAULT_SCALE_FACTOR) -> np.ndarray:
        """
        Normalizes digital numbers (DN) to surface reflectance [0.0, 1.0].
        Clips out invalid negative values.
        """
        reflectance = band_data.astype(np.float32) / scale_factor
        return np.clip(reflectance, 0.0, 1.0)

    @staticmethod
    def resample_band(band_data: np.ndarray, target_shape: Tuple[int, int], order: int = 1) -> np.ndarray:
        """
        Resamples a 2D band array to a target (height, width) using bilinear (order=1)
        or nearest neighbor (order=0) interpolation.
        """
        if band_data.shape == target_shape:
            return band_data

        zoom_factors = (
            target_shape[0] / band_data.shape[0],
            target_shape[1] / band_data.shape[1]
        )
        resampled = zoom(band_data, zoom_factors, order=order)
        return resampled[:target_shape[0], :target_shape[1]]

    @staticmethod
    def clip_to_subgrid(data: np.ndarray, row_bounds: Tuple[int, int], col_bounds: Tuple[int, int]) -> np.ndarray:
        """Clips array to specified pixel slice bounds."""
        r_start, r_end = row_bounds
        c_start, c_end = col_bounds
        return data[r_start:r_end, c_start:c_end]

    @staticmethod
    def align_bands(bands_dict: Dict[str, np.ndarray], reference_band: str = "B04") -> Dict[str, np.ndarray]:
        """
        Ensures all bands match the spatial dimension of the reference band (typically Red 10m).
        """
        if reference_band not in bands_dict:
            # Pick first available band as reference
            reference_band = next(iter(bands_dict.keys()))

        target_shape = bands_dict[reference_band].shape
        aligned = {}

        for band_name, data in bands_dict.items():
            if data.shape != target_shape:
                # Use nearest-neighbor for categorical SCL, bilinear for reflectance
                order = 0 if band_name.upper() == "SCL" else 1
                aligned[band_name] = SpatialProcessor.resample_band(data, target_shape, order=order)
            else:
                aligned[band_name] = data

        return aligned
