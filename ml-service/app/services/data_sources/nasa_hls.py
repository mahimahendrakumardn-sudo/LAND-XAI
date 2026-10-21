import logging
from typing import List, Dict, Any, Optional
from datetime import date
from app.services.data_sources.base import SatelliteDataSource

logger = logging.getLogger(__name__)

class NASAHLSSource(SatelliteDataSource):
    """
    NASA Harmonized Landsat Sentinel-2 (HLS) Version 2.0.
    Provides 30m seamless surface reflectance harmonized between Landsat-8/9 OLI (L30)
    and Sentinel-2 MSI (S30).
    Collections:
      - 'hls2-l30': NASA HLS Landsat 30m
      - 'hls2-s30': NASA HLS Sentinel-2 30m
    """

    STAC_API_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
    COLLECTIONS = ["hls2-l30", "hls2-s30"]

    @property
    def source_name(self) -> str:
        return "nasa_hls"

    def search(
        self,
        bbox: List[float],
        start_date: date,
        end_date: date,
        max_cloud_cover: float = 20.0
    ) -> List[Dict[str, Any]]:
        """Search Planetary Computer STAC for NASA HLS scenes."""
        try:
            from pystac_client import Client
            import planetary_computer as pc

            catalog = Client.open(self.STAC_API_URL, modifier=pc.sign_inplace)

            search = catalog.search(
                collections=self.COLLECTIONS,
                bbox=bbox,
                datetime=f"{start_date.isoformat()}/{end_date.isoformat()}",
                query={"eo:cloud_cover": {"lt": max_cloud_cover}},
                max_items=50
            )

            results = []
            for item in search.items():
                props = item.properties
                cloud_pct = props.get("eo:cloud_cover", 0.0)
                sensor = "Landsat-8/9 OLI" if "L30" in item.id else "Sentinel-2 MSI"

                results.append({
                    "scene_id": item.id,
                    "source": "nasa_hls",
                    "acquisition_date": props.get("datetime", "")[:10],
                    "cloud_cover_pct": round(float(cloud_pct), 2),
                    "platform": f"NASA HLS ({sensor})",
                    "geometry": item.geometry,
                    "bands": list(item.assets.keys()),
                    "quality_score": max(0.0, round(1.0 - (float(cloud_pct) / 100.0), 4)),
                    "metadata": {
                        "agency": "NASA / USGS",
                        "collection": item.collection_id,
                        "sensor": sensor,
                        "spatial_resolution": "30m",
                        "mgrs_tile": props.get("grid:code", props.get("s2:mgrs_tile")),
                        "solar_zenith": props.get("view:sun_zenith"),
                        "solar_azimuth": props.get("view:sun_azimuth"),
                        "stac_id": item.id,
                        "self_link": item.get_self_href()
                    },
                    "assets": {
                        k: {
                            "href": (v.href + ("&rescale=0,2500" if k == "rendered_preview" and "rescale=" not in v.href else "")),
                            "type": v.media_type
                        }
                        for k, v in item.assets.items()
                        if k in ["B01", "B02", "B03", "B04", "B05", "B06", "B07", "Fmask", "rendered_preview", "thumbnail"]
                    }
                })

            logger.info(f"NASA HLS search found {len(results)} scenes for bbox={bbox}")
            return results

        except Exception as e:
            logger.error(f"NASA HLS search error: {e}", exc_info=True)
            return self._fallback_search(bbox, start_date, end_date, max_cloud_cover)

    def _fallback_search(self, bbox, start_date, end_date, max_cloud_cover):
        """Fallback direct STAC query via httpx."""
        try:
            import httpx
            search_body = {
                "collections": self.COLLECTIONS,
                "bbox": bbox,
                "datetime": f"{start_date.isoformat()}T00:00:00Z/{end_date.isoformat()}T23:59:59Z",
                "limit": 50,
                "query": {"eo:cloud_cover": {"lt": max_cloud_cover}}
            }
            resp = httpx.post(f"{self.STAC_API_URL}/search", json=search_body, timeout=45)
            resp.raise_for_status()
            data = resp.json()

            results = []
            for feat in data.get("features", []):
                props = feat.get("properties", {})
                cloud_pct = props.get("eo:cloud_cover", 0.0)
                sensor = "Landsat-8/9 OLI" if "L30" in feat.get("id", "") else "Sentinel-2 MSI"

                results.append({
                    "scene_id": feat.get("id"),
                    "source": "nasa_hls",
                    "acquisition_date": props.get("datetime", "")[:10],
                    "cloud_cover_pct": round(float(cloud_pct), 2),
                    "platform": f"NASA HLS ({sensor})",
                    "geometry": feat.get("geometry"),
                    "bands": list(feat.get("assets", {}).keys()),
                    "quality_score": max(0.0, round(1.0 - (float(cloud_pct) / 100.0), 4)),
                    "metadata": {
                        "agency": "NASA / USGS",
                        "collection": feat.get("collection"),
                        "sensor": sensor,
                        "spatial_resolution": "30m",
                        "stac_id": feat.get("id")
                    },
                    "assets": {
                        k: {
                            "href": (v.get("href", "") + ("&rescale=0,2500" if k == "rendered_preview" and "rescale=" not in v.get("href", "") else "")),
                            "type": v.get("type")
                        }
                        for k, v in feat.get("assets", {}).items()
                        if k in ["B01", "B02", "B03", "B04", "B05", "B06", "B07", "Fmask", "rendered_preview", "thumbnail"]
                    }
                })
            return results
        except Exception as err:
            logger.error(f"NASA HLS fallback search failed: {err}")
            return []

    def get_metadata(self, scene_id: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a specific NASA HLS scene."""
        try:
            from pystac_client import Client
            import planetary_computer as pc

            catalog = Client.open(self.STAC_API_URL, modifier=pc.sign_inplace)
            search = catalog.search(collections=self.COLLECTIONS, ids=[scene_id])
            items = list(search.items())
            if items:
                it = items[0]
                return {
                    "scene_id": it.id,
                    "properties": it.properties,
                    "geometry": it.geometry,
                    "assets": {k: v.href for k, v in it.assets.items()}
                }
            return None
        except Exception as e:
            logger.error(f"Error retrieving NASA HLS metadata for {scene_id}: {e}")
            return None
