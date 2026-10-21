from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class ClassifyRequest(BaseModel):
    """Unified request for LULC classification."""
    features: Optional[List[float]] = Field(default=None, description="12 spectral reflectance and index values")
    spectral_values: Optional[Dict[str, float]] = Field(default=None, description="Key-value mapping of spectral bands and indices")
    location_id: Optional[str] = Field(default=None, description="Identifier of the spatial location or observation station")
    observation_id: Optional[str] = Field(default=None, description="Satellite observation scene ID")
    coordinates: Optional[List[float]] = Field(default=None, description="[latitude, longitude] or [x, y] coordinates")
    model_name: Optional[str] = Field(default=None, description="Model to use: random_forest, xgboost, prithvi_eo")
    bbox: Optional[List[float]] = Field(default=None, description="Optional bounding box")

class ClassifyPointRequest(BaseModel):
    """Classify a 12-feature spectral vector."""
    features: List[float] = Field(..., description="12 values: [blue, green, red, nir, swir1, swir2, ndvi, ndwi, ndbi, bsi, evi, mndwi]")
    model_name: Optional[str] = Field(default=None, description="Model name (random_forest, xgboost, prithvi_eo)")

class ClassifySpatialUnitRequest(BaseModel):
    """Classify a spatial station or unit."""
    location_id: str = Field(..., description="Unique spatial station or parcel identifier")
    spectral_values: Dict[str, float] = Field(..., description="Dictionary of band reflectance and spectral indices")
    coordinates: Optional[List[float]] = Field(default=None, description="[lat, lon]")
    model_name: Optional[str] = Field(default=None, description="Model name")

class ClassifySceneRequest(BaseModel):
    """Classify an entire scene via 2D raster sampling."""
    scene_id: str = Field(..., description="Satellite scene identifier")
    grid_size: Optional[int] = Field(default=20, ge=5, le=50, description="Spatial raster grid dimension (N x N)")
    model_name: Optional[str] = Field(default=None, description="Model name")

class SetActiveModelRequest(BaseModel):
    """Switch the default active LULC model."""
    model_name: str = Field(..., description="Model name: 'random_forest', 'xgboost', or 'prithvi_eo'")

class LulcClass(BaseModel):
    """Single LULC class specification."""
    id: int
    name: str
    color: str
    description: Optional[str] = None

class ClassificationResult(BaseModel):
    """Prediction result with posterior probabilities and uncertainty entropy."""
    predicted_class: str
    class_id: int
    color: str
    confidence: float
    uncertainty_entropy: float
    model_used: str
    model_version: str
    probabilities: Dict[str, float]
    location_id: Optional[str] = None
    coordinates: Optional[List[float]] = None
    timestamp: Optional[str] = None

class SceneDistributionItem(BaseModel):
    class_id: int
    name: str
    color: str
    pixel_count: int
    percentage: float

class SceneClassificationResult(BaseModel):
    scene_id: str
    model_used: str
    grid_dimensions: Dict[str, int]
    mean_confidence: float
    distribution: List[SceneDistributionItem]
    generated_at: str
