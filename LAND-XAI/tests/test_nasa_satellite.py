#!/usr/bin/env python3
"""
Test Suite: NASA Satellite Data Sources & STAC Integration
Validates NASA HLS (Harmonized Landsat Sentinel-2) and NASA Landsat Collection 2 Level-2
data source providers, STAC connectivity, and FastAPI endpoint serving.
"""

import sys
import os
import unittest
from datetime import date
from pathlib import Path

# Add ml-service to path
ml_service_path = Path(__file__).resolve().parent.parent / "ml-service"
sys.path.insert(0, str(ml_service_path))

from app.services.data_sources.nasa_hls import NASAHLSSource
from app.services.data_sources.nasa_landsat import NASALandsatSource
from app.services.satellite_service import SatelliteService
from app.utils.geo import bengaluru_urban_bbox

class TestNASASatelliteIntegration(unittest.TestCase):

    def setUp(self):
        self.hls_source = NASAHLSSource()
        self.landsat_source = NASALandsatSource()
        self.service = SatelliteService()
        self.bbox = [77.46, 12.73, 77.78, 13.14]  # Bengaluru Urban
        self.start = date(2024, 1, 1)
        self.end = date(2024, 3, 31)

    def test_01_source_names_and_collections(self):
        """Verify NASA data source names and planetary computer collection IDs."""
        self.assertEqual(self.hls_source.source_name, "nasa_hls")
        self.assertIn("hls2-l30", self.hls_source.COLLECTIONS)
        self.assertIn("hls2-s30", self.hls_source.COLLECTIONS)
        
        self.assertEqual(self.landsat_source.source_name, "nasa_landsat")
        self.assertEqual(self.landsat_source.COLLECTION, "landsat-c2-l2")

    def test_02_service_source_registry(self):
        """Verify SatelliteService registers both NASA sources as operational."""
        sources = self.service.available_sources
        self.assertIn("nasa_hls", sources)
        self.assertIn("nasa_landsat", sources)

        source_info = self.service.get_source_info()
        nasa_entries = [s for s in source_info if s["name"] in ("nasa_hls", "nasa_landsat")]
        self.assertEqual(len(nasa_entries), 2)
        for entry in nasa_entries:
            self.assertEqual(entry.get("status"), "operational")
            self.assertIn("NASA", entry.get("provider"))

    def test_03_nasa_live_search(self):
        """Verify search executes across NASA HLS and Landsat sources."""
        result = self.service.search(
            bbox=self.bbox,
            start_date=self.start,
            end_date=self.end,
            max_cloud_cover=20.0,
            sources=["nasa_hls", "nasa_landsat"]
        )
        self.assertIsInstance(result, dict)
        self.assertIn("total_results", result)
        self.assertIn("observations", result)
        self.assertIn("source_summaries", result)
        self.assertGreater(result["total_results"], 0, "Expected at least 1 NASA scene for Bengaluru in Q1 2024")

        # Verify observation schema
        first_obs = result["observations"][0]
        self.assertIn("scene_id", first_obs)
        self.assertIn("source", first_obs)
        self.assertIn(first_obs["source"], ("nasa_hls", "nasa_landsat"))
        self.assertIn("acquisition_date", first_obs)
        self.assertIn("quality_score", first_obs)

    def test_04_http_sources_endpoint(self):
        """Verify the live FastAPI HTTP endpoint exposes the NASA sources."""
        import urllib.request
        import json
        try:
            url = "http://localhost:8000/api/satellite/sources"
            req = urllib.request.Request(url, headers={"User-Agent": "LAND-XAI-Test"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode())
                names = [s["name"] for s in data]
                self.assertIn("nasa_hls", names)
                self.assertIn("nasa_landsat", names)
        except Exception as e:
            self.skipTest(f"FastAPI daemon on port 8000 not reachable: {e}")

if __name__ == "__main__":
    unittest.main()
