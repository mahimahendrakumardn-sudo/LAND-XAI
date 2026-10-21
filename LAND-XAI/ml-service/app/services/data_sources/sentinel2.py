import logging
from typing import List, Dict, Any, Optional
from datetime import date
from app.services.data_sources.base import SatelliteDataSource

logger = logging.getLogger(__name__)

class Sentinel2Source(SatelliteDataSource):
    STAC_API_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
    COLLECTION = "sentinel-2-l2a"
    
    @property
    def source_name(self) -> str:
        return "sentinel2"
    
    def search(self, bbox, start_date, end_date, max_cloud_cover=20.0):
        """Search Planetary Computer STAC for Sentinel-2 L2A scenes."""
        try:
            from pystac_client import Client
            import planetary_computer as pc
            
            catalog = Client.open(self.STAC_API_URL, modifier=pc.sign_inplace)
            
            search = catalog.search(
                collections=[self.COLLECTION],
                bbox=bbox,
                datetime=f"{start_date.isoformat()}/{end_date.isoformat()}",
                query={"eo:cloud_cover": {"lt": max_cloud_cover}},
                max_items=100
            )
            
            results = []
            for item in search.items():
                geom = item.geometry
                props = item.properties
                results.append({
                    "scene_id": item.id,
                    "source": "sentinel2",
                    "acquisition_date": props.get("datetime", "")[:10],
                    "cloud_cover_pct": props.get("eo:cloud_cover", 0),
                    "platform": props.get("platform", "sentinel-2"),
                    "geometry": geom,
                    "bands": list(item.assets.keys()),
                    "quality_score": max(0, 1.0 - (props.get("eo:cloud_cover", 0) / 100.0)),
                    "metadata": {
                        "constellation": props.get("constellation"),
                        "instrument": props.get("instruments", []),
                        "gsd": props.get("gsd"),
                        "processing_level": props.get("s2:product_type"),
                        "tile_id": props.get("s2:mgrs_tile"),
                        "orbit_number": props.get("sat:relative_orbit"),
                        "stac_id": item.id,
                        "self_link": item.get_self_href()
                    },
                    "assets": {k: {"href": v.href, "type": v.media_type} for k, v in item.assets.items() if k in ["B02", "B03", "B04", "B08", "B8A", "B05", "B06", "B07", "B11", "B12", "SCL", "visual", "rendered_preview", "thumbnail"]}
                })
            
            logger.info(f"Sentinel-2 search found {len(results)} scenes for bbox={bbox}, dates={start_date} to {end_date}")
            return results
            
        except ImportError:
            logger.warning("pystac_client or planetary_computer not installed. Using fallback.")
            return self._fallback_search(bbox, start_date, end_date, max_cloud_cover)
        except Exception as e:
            logger.error(f"Sentinel-2 search error: {e}")
            raise
    
    def _fallback_search(self, bbox, start_date, end_date, max_cloud_cover):
        """Fallback using direct STAC API via httpx when pystac_client not available."""
        import httpx
        import json
        
        search_body = {
            "collections": [self.COLLECTION],
            "bbox": bbox,
            "datetime": f"{start_date.isoformat()}T00:00:00Z/{end_date.isoformat()}T23:59:59Z",
            "limit": 100,
            "query": {"eo:cloud_cover": {"lt": max_cloud_cover}}
        }
        
        resp = httpx.post(f"{self.STAC_API_URL}/search", json=search_body, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        
        results = []
        for feature in data.get("features", []):
            props = feature.get("properties", {})
            results.append({
                "scene_id": feature.get("id"),
                "source": "sentinel2",
                "acquisition_date": props.get("datetime", "")[:10],
                "cloud_cover_pct": props.get("eo:cloud_cover", 0),
                "platform": props.get("platform", "sentinel-2"),
                "geometry": feature.get("geometry"),
                "bands": list(feature.get("assets", {}).keys()),
                "quality_score": max(0, 1.0 - (props.get("eo:cloud_cover", 0) / 100.0)),
                "metadata": {
                    "constellation": props.get("constellation"),
                    "instrument": props.get("instruments", []),
                    "gsd": props.get("gsd"),
                    "processing_level": props.get("s2:product_type"),
                    "tile_id": props.get("s2:mgrs_tile"),
                    "stac_id": feature.get("id")
                },
                "assets": {}
            })
        
        logger.info(f"Sentinel-2 fallback search found {len(results)} scenes")
        return results
    
    def get_metadata(self, scene_id):
        """Get metadata for a specific Sentinel-2 scene."""
        try:
            from pystac_client import Client
            import planetary_computer as pc
            
            catalog = Client.open(self.STAC_API_URL, modifier=pc.sign_inplace)
            search = catalog.search(collections=[self.COLLECTION], ids=[scene_id])
            items = list(search.items())
            if items:
                item = items[0]
                return {
                    "scene_id": item.id,
                    "properties": item.properties,
                    "geometry": item.geometry,
                    "assets": {k: v.href for k, v in item.assets.items()}
                }
            return None
        except Exception as e:
            logger.error(f"Error getting metadata for {scene_id}: {e}")
            return None
