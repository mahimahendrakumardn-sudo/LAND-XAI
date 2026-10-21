import logging
from datetime import date
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query
from app.schemas.satellite import SatelliteSearchRequest
from app.services.satellite_service import SatelliteService

logger = logging.getLogger(__name__)
router = APIRouter()

satellite_service = SatelliteService()

@router.post("/search")
def search_satellite(request: SatelliteSearchRequest):
    """Search for available satellite observations.
    
    Searches across specified data sources for satellite imagery 
    matching the given spatial and temporal parameters.
    """
    try:
        results = satellite_service.search(
            bbox=request.bbox,
            start_date=request.start_date,
            end_date=request.end_date,
            max_cloud_cover=request.max_cloud_cover,
            sources=request.sources
        )
        return results
    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search/bengaluru")
def search_bengaluru(
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: date = Query(..., description="End date (YYYY-MM-DD)"),
    max_cloud_cover: float = Query(20.0, description="Maximum cloud cover percentage"),
    sources: Optional[str] = Query("sentinel2", description="Comma-separated sources")
):
    """Quick search: Bengaluru Urban area."""
    source_list = [s.strip() for s in sources.split(",")] if sources else ["sentinel2"]
    try:
        return satellite_service.search_bengaluru(
            start_date=start_date,
            end_date=end_date,
            max_cloud_cover=max_cloud_cover,
            sources=source_list
        )
    except Exception as e:
        logger.error(f"Bengaluru search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search/karnataka")
def search_karnataka(
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: date = Query(..., description="End date (YYYY-MM-DD)"),
    max_cloud_cover: float = Query(20.0, description="Maximum cloud cover percentage"),
    sources: Optional[str] = Query("sentinel2", description="Comma-separated sources")
):
    """Quick search: full Karnataka state."""
    source_list = [s.strip() for s in sources.split(",")] if sources else ["sentinel2"]
    try:
        return satellite_service.search_karnataka(
            start_date=start_date,
            end_date=end_date,
            max_cloud_cover=max_cloud_cover,
            sources=source_list
        )
    except Exception as e:
        logger.error(f"Karnataka search error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metadata/{source}/{scene_id:path}")
def get_scene_metadata(source: str, scene_id: str):
    """Get detailed metadata for a specific satellite scene."""
    result = satellite_service.get_metadata(source, scene_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Scene {scene_id} not found in {source}")
    return result

@router.get("/sources")
def get_sources():
    """List all supported satellite data sources with details."""
    return satellite_service.get_source_info()

@router.get("/sources/names")
def get_source_names():
    """List available source identifiers."""
    return satellite_service.available_sources

@router.get("/preview-image")
def get_preview_image(
    url: str = Query(..., description="Satellite image preview URL to proxy and contrast-enhance"),
    download: bool = Query(False, description="Whether to trigger file download with Content-Disposition"),
    filename: Optional[str] = Query(None, description="Optional filename for downloaded image")
):
    """Proxy and stream satellite preview image with auto contrast-enhancement and CORS headers."""
    import httpx
    import io
    from PIL import Image
    import numpy as np
    from fastapi.responses import Response

    try:
        # Automatically inject optimal reflectance rescale if missing from Planetary Computer TiTiler URL
        target_url = url
        if ("collection=hls2-" in target_url or "collection=hls" in target_url) and "rescale=" not in target_url:
            target_url += "&rescale=0,2500"
        elif "collection=landsat-c2-l2" in target_url and "rescale=" not in target_url:
            target_url += "&rescale=7000,16000"

        resp = httpx.get(target_url, timeout=30.0, follow_redirects=True)
        resp.raise_for_status()
        content = resp.content

        # Check if image is dark and contrast-stretch if needed
        try:
            img = Image.open(io.BytesIO(content))
            arr = np.array(img)
            if arr.ndim >= 3:
                rgb = arr[:, :, :3]
                alpha = arr[:, :, 3] if arr.shape[-1] == 4 else np.ones(arr.shape[:2], dtype=bool)
                valid = alpha > 0
                if valid.sum() > 0:
                    mean_val = float(rgb[valid].mean())
                    p90 = float(np.percentile(rgb[valid], 90.0))
                    # If dark image (mean < 45 or 90th percentile < 60), apply auto 1%-99% histogram stretch
                    if mean_val < 45.0 or p90 < 60.0:
                        p_low = float(np.percentile(rgb[valid], 1.0))
                        p_high = float(np.percentile(rgb[valid], 99.0))
                        if p_high > p_low + 2.0:
                            stretched = np.clip(((rgb.astype(np.float32) - p_low) / (p_high - p_low)) * 255.0, 0, 255).astype(np.uint8)
                            if arr.shape[-1] == 4:
                                enhanced_arr = np.dstack([stretched, alpha])
                            else:
                                enhanced_arr = stretched
                            enhanced_img = Image.fromarray(enhanced_arr)
                            buf = io.BytesIO()
                            enhanced_img.save(buf, format="PNG")
                            content = buf.getvalue()
        except Exception as img_err:
            logger.warning(f"Could not analyze/enhance preview image: {img_err}")

        media_type = resp.headers.get("content-type", "image/png")
        headers = {"Cache-Control": "public, max-age=86400"}
        if download:
            safe_name = filename if filename else "satellite_scene.png"
            if not safe_name.lower().endswith(('.png', '.jpg', '.jpeg')):
                safe_name += ".png"
            headers["Content-Disposition"] = f'attachment; filename="{safe_name}"'

        return Response(content=content, media_type=media_type, headers=headers)
    except Exception as e:
        logger.error(f"Error proxying preview image: {e}")
        raise HTTPException(status_code=500, detail=str(e))


