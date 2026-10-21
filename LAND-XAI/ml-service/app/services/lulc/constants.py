from typing import Dict, List, Any

# Standard 6-Class LULC Scheme for LAND-XAI Karnataka
LULC_CLASSES: List[Dict[str, Any]] = [
    {"id": 0, "name": "Built-up", "color": "#E41A1C", "description": "Urban structures, roads, industrial facilities, concrete surfaces"},
    {"id": 1, "name": "Cropland", "color": "#FFD700", "description": "Cultivated agricultural lands, paddy fields, plantations, orchards"},
    {"id": 2, "name": "Tree/Forest", "color": "#4DAF4A", "description": "Dense and open canopy forest, Western Ghats reserves, agroforestry"},
    {"id": 3, "name": "Grassland", "color": "#A6D854", "description": "Pastures, scrublands, open savannah grasslands, Hessarghatta biome"},
    {"id": 4, "name": "Water", "color": "#377EB8", "description": "Lakes, reservoirs, rivers (Cauvery, Krishna basins), wetlands, tanks"},
    {"id": 5, "name": "Bare/Sparse land", "color": "#D2B48C", "description": "Cleared earth, construction sites, rocky outcrops, dry riverbeds"}
]

LULC_CLASS_NAMES: List[str] = [c["name"] for c in LULC_CLASSES]
LULC_CLASS_TO_ID: Dict[str, int] = {c["name"]: c["id"] for c in LULC_CLASSES}
LULC_ID_TO_CLASS: Dict[int, str] = {c["id"]: c["name"] for c in LULC_CLASSES}
LULC_ID_TO_COLOR: Dict[int, str] = {c["id"]: c["color"] for c in LULC_CLASSES}

# Standard 12-Feature Spectral & Index vector for classification
FEATURE_NAMES: List[str] = [
    "blue", "green", "red", "nir", "swir1", "swir2",
    "ndvi", "ndwi", "ndbi", "bsi", "evi", "mndwi"
]
