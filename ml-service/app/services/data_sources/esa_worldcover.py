import logging
from typing import List, Dict, Any
from datetime import date
from app.services.data_sources.base import SatelliteDataSource

logger = logging.getLogger(__name__)

class ESAWorldCoverSource(SatelliteDataSource):
    """ESA WorldCover 10m LULC baseline dataset."""
    
    STAC_API_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
    COLLECTION = "esa-worldcover"
    
    @property
    def source_name(self) -> str:
        return "esa_worldcover"
    
    def search(self, bbox, start_date, end_date, max_cloud_cover=20.0):
        """Search for ESA WorldCover data."""
        try:
            from pystac_client import Client
            import planetary_computer as pc
            
            catalog = Client.open(self.STAC_API_URL, modifier=pc.sign_inplace)
            search = catalog.search(
                collections=[self.COLLECTION],
                bbox=bbox,
                datetime=f"{start_date.isoformat()}/{end_date.isoformat()}"
            )
            
            results = []
            for item in search.items():
                props = item.properties
                results.append({
                    "scene_id": item.id,
                    "source": "esa_worldcover",
                    "acquisition_date": props.get("datetime", props.get("start_datetime", ""))[:10] if props.get("datetime") or props.get("start_datetime") else None,
                    "cloud_cover_pct": None,  # WorldCover is a composite
                    "platform": "esa_worldcover",
                    "geometry": item.geometry,
                    "bands": list(item.assets.keys()),
                    "quality_score": 1.0,  # Curated product
                    "metadata": {
                        "version": props.get("esa_worldcover:product_version"),
                        "description": "ESA WorldCover 10m land cover",
                        "classes": 11
                    },
                    "assets": {k: {"href": v.href, "type": v.media_type} for k, v in item.assets.items()}
                })
            
            logger.info(f"ESA WorldCover search found {len(results)} tiles")
            return results
            
        except ImportError:
            logger.warning("pystac_client not installed")
            return []
        except Exception as e:
            logger.error(f"ESA WorldCover search error: {e}")
            return []
    
    def get_metadata(self, scene_id):
        """Get metadata for specific WorldCover tile."""
        try:
            from pystac_client import Client
            import planetary_computer as pc
            
            catalog = Client.open(self.STAC_API_URL, modifier=pc.sign_inplace)
            search = catalog.search(collections=[self.COLLECTION], ids=[scene_id])
            items = list(search.items())
            if items:
                return {"scene_id": items[0].id, "properties": items[0].properties}
            return None
        except Exception as e:
            logger.error(f"WorldCover metadata error: {e}")
            return None
