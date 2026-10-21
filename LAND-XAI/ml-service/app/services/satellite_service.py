import logging
from typing import List, Dict, Any, Optional
from datetime import date, datetime
from app.services.data_sources.sentinel2 import Sentinel2Source
from app.services.data_sources.dynamic_world import DynamicWorldSource  
from app.services.data_sources.esa_worldcover import ESAWorldCoverSource
from app.services.data_sources.nasa_hls import NASAHLSSource
from app.services.data_sources.nasa_landsat import NASALandsatSource
from app.utils.geo import karnataka_bbox, bengaluru_urban_bbox

logger = logging.getLogger(__name__)

class SatelliteService:
    """Satellite data acquisition service supporting multiple Earth Observation sources."""
    
    def __init__(self):
        self._sources = {
            "sentinel2": Sentinel2Source(),
            "dynamic_world": DynamicWorldSource(),
            "esa_worldcover": ESAWorldCoverSource(),
            "nasa_hls": NASAHLSSource(),
            "nasa_landsat": NASALandsatSource(),
        }
    
    @property
    def available_sources(self) -> List[str]:
        return list(self._sources.keys())
    
    def search(self, bbox: List[float], start_date: date, end_date: date,
               max_cloud_cover: float = 20.0, 
               sources: Optional[List[str]] = None) -> Dict[str, Any]:
        """Search for available satellite observations across specified sources."""
        if sources is None:
            sources = ["sentinel2"]
        
        all_results = []
        source_summaries = {}
        errors = []
        
        for source_name in sources:
            if source_name not in self._sources:
                errors.append(f"Unknown source: {source_name}")
                continue
            
            try:
                source = self._sources[source_name]
                results = source.search(bbox, start_date, end_date, max_cloud_cover)
                all_results.extend(results)
                source_summaries[source_name] = {
                    "count": len(results),
                    "status": "success"
                }
                logger.info(f"Source {source_name}: {len(results)} results")
            except Exception as e:
                logger.error(f"Error searching {source_name}: {e}")
                source_summaries[source_name] = {
                    "count": 0,
                    "status": "error",
                    "error": str(e)
                }
                errors.append(f"{source_name}: {str(e)}")
        
        # Sort by date
        all_results.sort(key=lambda x: x.get("acquisition_date") or "", reverse=True)
        
        return {
            "total_results": len(all_results),
            "search_parameters": {
                "bbox": bbox,
                "start_date": str(start_date),
                "end_date": str(end_date),
                "max_cloud_cover": max_cloud_cover,
                "sources": sources
            },
            "source_summaries": source_summaries,
            "observations": all_results,
            "errors": errors if errors else None
        }
    
    def search_bengaluru(self, start_date: date, end_date: date, 
                         max_cloud_cover: float = 20.0,
                         sources: Optional[List[str]] = None) -> Dict[str, Any]:
        """Convenience: search for data over Bengaluru Urban."""
        return self.search(
            bbox=bengaluru_urban_bbox(),
            start_date=start_date,
            end_date=end_date,
            max_cloud_cover=max_cloud_cover,
            sources=sources
        )
    
    def search_karnataka(self, start_date: date, end_date: date,
                         max_cloud_cover: float = 20.0,
                         sources: Optional[List[str]] = None) -> Dict[str, Any]:
        """Convenience: search for data over Karnataka."""
        return self.search(
            bbox=karnataka_bbox(),
            start_date=start_date,
            end_date=end_date,
            max_cloud_cover=max_cloud_cover,
            sources=sources
        )
    
    def get_metadata(self, source: str, scene_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed metadata for a specific scene."""
        if source not in self._sources:
            return None
        return self._sources[source].get_metadata(scene_id)
    
    def get_source_info(self) -> List[Dict[str, Any]]:
        """Get information about all available data sources."""
        return [
            {
                "name": "sentinel2",
                "display_name": "Sentinel-2 L2A",
                "provider": "ESA Copernicus",
                "resolution": "10m/20m/60m",
                "revisit": "5 days",
                "access": "Microsoft Planetary Computer (STAC)",
                "use": "Primary multi-temporal satellite source"
            },
            {
                "name": "dynamic_world",
                "display_name": "Dynamic World",
                "provider": "Google / World Resources Institute",
                "resolution": "10m",
                "revisit": "Near real-time (per Sentinel-2 pass)",
                "access": "Google Earth Engine",
                "use": "LULC labels and per-class probability",
                "requires": "GEE authentication"
            },
            {
                "name": "esa_worldcover",
                "display_name": "ESA WorldCover",
                "provider": "ESA",
                "resolution": "10m",
                "versions": ["2020 (v100)", "2021 (v200)"],
                "access": "Microsoft Planetary Computer (STAC)",
                "use": "Reference/baseline LULC dataset"
            },
            {
                "name": "nasa_hls",
                "display_name": "NASA Harmonized Landsat Sentinel-2 (HLS)",
                "provider": "NASA / USGS",
                "resolution": "30m",
                "revisit": "2-3 days (Combined)",
                "collections": ["hls2-l30", "hls2-s30"],
                "access": "Microsoft Planetary Computer (STAC)",
                "use": "Pretraining backbone for Prithvi-EO, cross-sensor harmonization",
                "status": "operational"
            },
            {
                "name": "nasa_landsat",
                "display_name": "NASA/USGS Landsat Collection 2 Level-2",
                "provider": "NASA / USGS",
                "resolution": "30m",
                "revisit": "8-16 days",
                "access": "Microsoft Planetary Computer (STAC)",
                "use": "Multi-decadal historical baseline (1984–present)",
                "status": "operational"
            }
        ]
