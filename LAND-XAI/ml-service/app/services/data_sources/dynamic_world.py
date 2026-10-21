import logging
from typing import List, Dict, Any
from datetime import date
from app.services.data_sources.base import SatelliteDataSource

logger = logging.getLogger(__name__)

class DynamicWorldSource(SatelliteDataSource):
    """Dynamic World LULC data from Google Earth Engine.
    NOTE: Requires Google Earth Engine authentication.
    """
    
    @property
    def source_name(self) -> str:
        return "dynamic_world"
    
    def search(self, bbox, start_date, end_date, max_cloud_cover=20.0):
        """Search for Dynamic World data via GEE."""
        try:
            import ee
            try:
                ee.Initialize(opt_url='https://earthengine-highvolume.googleapis.com')
            except Exception:
                logger.warning("Google Earth Engine not authenticated. Run 'earthengine authenticate' first.")
                return self._describe_source()
            
            region = ee.Geometry.Rectangle(bbox)
            dw_collection = (ee.ImageCollection('GOOGLE/DYNAMICWORLD/V1')
                .filterBounds(region)
                .filterDate(str(start_date), str(end_date)))
            
            count = dw_collection.size().getInfo()
            
            # Get sample of image metadata (not downloading images)
            results = []
            images = dw_collection.limit(100).getInfo()
            for img in images.get('features', []):
                props = img.get('properties', {})
                results.append({
                    "scene_id": img.get('id', ''),
                    "source": "dynamic_world",
                    "acquisition_date": props.get('system:time_start', ''),
                    "cloud_cover_pct": None,
                    "platform": "dynamic_world",
                    "geometry": img.get('geometry', {}),
                    "bands": ["water", "trees", "grass", "flooded_vegetation", "crops", "shrub_and_scrub", "built", "bare", "snow_and_ice", "label"],
                    "quality_score": None,
                    "metadata": {
                        "total_in_collection": count,
                        "source": "Google/WRI Dynamic World"
                    },
                    "assets": {}
                })
            
            logger.info(f"Dynamic World: found {count} images total, returning {len(results)}")
            return results
            
        except ImportError:
            logger.warning("earthengine-api not installed")
            return self._describe_source()
        except Exception as e:
            logger.error(f"Dynamic World search error: {e}")
            return self._describe_source()
    
    def _describe_source(self):
        """Return source description when GEE is not available."""
        return [{
            "scene_id": "dynamic_world_not_authenticated",
            "source": "dynamic_world",
            "acquisition_date": None,
            "cloud_cover_pct": None,
            "platform": "dynamic_world",
            "geometry": None,
            "bands": ["water", "trees", "grass", "flooded_vegetation", "crops", "shrub_and_scrub", "built", "bare", "snow_and_ice", "label"],
            "quality_score": None,
            "metadata": {
                "status": "requires_authentication",
                "message": "Google Earth Engine authentication required. Run 'earthengine authenticate'.",
                "source_url": "https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_DYNAMICWORLD_V1"
            },
            "assets": {}
        }]
    
    def get_metadata(self, scene_id):
        return {"status": "requires_gee_authentication"}
