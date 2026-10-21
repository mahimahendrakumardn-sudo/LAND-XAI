import logging
from typing import List, Dict, Any, Optional
from datetime import date
from app.services.data_sources.base import SatelliteDataSource

logger = logging.getLogger(__name__)

class NASALandsatSource(SatelliteDataSource):
    """
    USGS / NASA Landsat Collection 2 Level-2 Surface Reflectance.
    Enables multi-decadal historical observation baselines (1984–present)
    across Landsat-5/7/8/9 at 30m spatial resolution.
    Collection: 'landsat-c2-l2'
    """

    STAC_API_URL = "https://planetarycomputer.microsoft.com/api/stac/v1"
    COLLECTION = "landsat-c2-l2"

    @property
    def source_name(self) -> str:
        return "nasa_landsat"

    def search(
        self,
        bbox: List[float],
        start_date: date,
        end_date: date,
        max_cloud_cover: float = 20.0
    ) -> List[Dict[str, Any]]:
        """Search Planetary Computer STAC for NASA Landsat C2-L2 scenes."""
        try:
            from pystac_client import Client
            import planetary_computer as pc

            catalog = Client.open(self.STAC_API_URL, modifier=pc.sign_inplace)

            search = catalog.search(
                collections=[self.COLLECTION],
                bbox=bbox,
                datetime=f"{start_date.isoformat()}/{end_date.isoformat()}",
                query={"eo:cloud_cover": {"lt": max_cloud_cover}},
                max_items=40
            )

            results = []
            for item in search.items():
                props = item.properties
                cloud_pct = props.get("eo:cloud_cover", 0.0)
                platform = props.get("platform", "landsat-8/9")

                results.append({
                    "scene_id": item.id,
                    "source": "nasa_landsat",
                    "acquisition_date": props.get("datetime", "")[:10],
                    "cloud_cover_pct": round(float(cloud_pct), 2),
                    "platform": f"NASA/USGS {platform.upper()}",
                    "geometry": item.geometry,
                    "bands": list(item.assets.keys()),
                    "quality_score": max(0.0, round(1.0 - (float(cloud_pct) / 100.0), 4)),
                    "metadata": {
                        "agency": "NASA / USGS",
                        "collection": self.COLLECTION,
                        "platform": platform,
                        "spatial_resolution": "30m",
                        "wrs_path": props.get("landsat:wrs_path"),
                        "wrs_row": props.get("landsat:wrs_row"),
                        "sun_elevation": props.get("view:sun_elevation"),
                        "sun_azimuth": props.get("view:sun_azimuth"),
                        "stac_id": item.id
                    },
                    "assets": {
                        k: {
                            "href": (v.href + ("&rescale=7000,16000" if k == "rendered_preview" and "rescale=" not in v.href else "")),
                            "type": v.media_type
                        }
                        for k, v in item.assets.items()
                        if k in ["blue", "green", "red", "nir08", "swir16", "swir22", "qa_pixel", "rendered_preview", "thumbnail"]
                    }
                })

            logger.info(f"NASA Landsat search found {len(results)} scenes for bbox={bbox}")
            return results

        except Exception as e:
            logger.error(f"NASA Landsat search error: {e}", exc_info=True)
            return []

    def get_metadata(self, scene_id: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a specific NASA Landsat scene."""
        try:
            from pystac_client import Client
            import planetary_computer as pc

            catalog = Client.open(self.STAC_API_URL, modifier=pc.sign_inplace)
            search = catalog.search(collections=[self.COLLECTION], ids=[scene_id])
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
            logger.error(f"Error retrieving NASA Landsat metadata for {scene_id}: {e}")
            return None
