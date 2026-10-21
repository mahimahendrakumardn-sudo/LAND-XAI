from typing import List, Dict, Any

def karnataka_bbox() -> List[float]:
    """Returns the approximate bounding box of Karnataka [minx, miny, maxx, maxy]."""
    return [74.0515, 11.5946, 78.5881, 18.4502]

def bengaluru_urban_bbox() -> List[float]:
    """Returns the approximate bounding box of Bengaluru Urban."""
    return [77.46, 12.73, 77.78, 13.14]

def validate_geometry(geojson: Dict[str, Any]) -> bool:
    """Validates if the provided dict is a valid GeoJSON geometry."""
    if not isinstance(geojson, dict) or "type" not in geojson or "coordinates" not in geojson:
        return False
    return True

def calculate_area(geometry: Dict[str, Any]) -> float:
    """
    Calculates the approximate area in square meters.
    Stub implementation.
    """
    if not validate_geometry(geometry):
        return 0.0
    return 1000.0  # Stub value
