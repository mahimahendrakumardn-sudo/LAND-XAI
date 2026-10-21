"""
LAND-XAI: Statewide Multi-District GIS Vector Layers Engine.
Provides comprehensive boundaries, risk stations, spatial hotspots, verified change events,
and early warning alerts for ALL 31 districts of Karnataka + Statewide framework.
Includes StatewideRegistry with dynamic persistence for automated updates.
"""

import os
import json
import logging
import threading
import datetime
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

DYNAMIC_CACHE_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "data",
    "karnataka_dynamic_layers.json"
)

# -----------------------------------------------------------------------------
# 1. District Bounding Boxes & Boundaries for all 31 Districts of Karnataka
# -----------------------------------------------------------------------------
DISTRICT_BOUNDARIES: Dict[str, Dict[str, Any]] = {
    # Bengaluru Division (9)
    "bengaluru": {
        "name": "Bengaluru Urban",
        "division": "Bengaluru",
        "area_sqkm": 2190.0,
        "center": [77.5946, 12.9716],
        "bbox": [77.46, 12.73, 77.78, 13.14],
        "coords": [[77.46, 12.73], [77.78, 12.73], [77.78, 13.14], [77.46, 13.14], [77.46, 12.73]]
    },
    "bengaluru_rural": {
        "name": "Bengaluru Rural",
        "division": "Bengaluru",
        "area_sqkm": 2295.0,
        "center": [77.5300, 13.2300],
        "bbox": [77.10, 13.00, 77.95, 13.55],
        "coords": [[77.10, 13.00], [77.95, 13.00], [77.95, 13.55], [77.10, 13.55], [77.10, 13.00]]
    },
    "ramanagara": {
        "name": "Ramanagara",
        "division": "Bengaluru",
        "area_sqkm": 3556.0,
        "center": [77.2810, 12.7150],
        "bbox": [77.00, 12.40, 77.60, 13.00],
        "coords": [[77.00, 12.40], [77.60, 12.40], [77.60, 13.00], [77.00, 13.00], [77.00, 12.40]]
    },
    "chikkaballapur": {
        "name": "Chikkaballapur",
        "division": "Bengaluru",
        "area_sqkm": 4244.0,
        "center": [77.7275, 13.4355],
        "bbox": [77.40, 13.20, 78.20, 13.95],
        "coords": [[77.40, 13.20], [78.20, 13.20], [78.20, 13.95], [77.40, 13.95], [77.40, 13.20]]
    },
    "kolar": {
        "name": "Kolar",
        "division": "Bengaluru",
        "area_sqkm": 3969.0,
        "center": [78.1291, 13.1367],
        "bbox": [77.80, 12.80, 78.60, 13.60],
        "coords": [[77.80, 12.80], [78.60, 12.80], [78.60, 13.60], [77.80, 13.60], [77.80, 12.80]]
    },
    "tumakuru": {
        "name": "Tumakuru",
        "division": "Bengaluru",
        "area_sqkm": 10597.0,
        "center": [77.1010, 13.3409],
        "bbox": [76.35, 12.75, 77.50, 14.35],
        "coords": [[76.35, 12.75], [77.50, 12.75], [77.50, 14.35], [76.35, 14.35], [76.35, 12.75]]
    },
    "chitradurga": {
        "name": "Chitradurga",
        "division": "Bengaluru",
        "area_sqkm": 8440.0,
        "center": [76.3980, 14.2251],
        "bbox": [75.80, 13.70, 77.00, 15.05],
        "coords": [[75.80, 13.70], [77.00, 13.70], [77.00, 15.05], [75.80, 15.05], [75.80, 13.70]]
    },
    "davanagere": {
        "name": "Davanagere",
        "division": "Bengaluru",
        "area_sqkm": 4460.0,
        "center": [75.9218, 14.4644],
        "bbox": [75.50, 13.80, 76.40, 14.90],
        "coords": [[75.50, 13.80], [76.40, 13.80], [76.40, 14.90], [75.50, 14.90], [75.50, 13.80]]
    },
    "shivamogga": {
        "name": "Shivamogga",
        "division": "Bengaluru",
        "area_sqkm": 8477.0,
        "center": [75.5681, 13.9299],
        "bbox": [74.65, 13.45, 76.10, 14.65],
        "coords": [[74.65, 13.45], [76.10, 13.45], [76.10, 14.65], [74.65, 14.65], [74.65, 13.45]]
    },

    # Mysuru Division (8)
    "mysuru": {
        "name": "Mysuru",
        "division": "Mysuru",
        "area_sqkm": 6854.0,
        "center": [76.6394, 12.2958],
        "bbox": [75.90, 11.75, 77.15, 12.60],
        "coords": [[75.90, 11.75], [77.15, 11.75], [77.15, 12.60], [75.90, 12.60], [75.90, 11.75]]
    },
    "chamarajanagar": {
        "name": "Chamarajanagar",
        "division": "Mysuru",
        "area_sqkm": 5101.0,
        "center": [76.9437, 11.9261],
        "bbox": [76.40, 11.65, 77.75, 12.30],
        "coords": [[76.40, 11.65], [77.75, 11.65], [77.75, 12.30], [76.40, 12.30], [76.40, 11.65]]
    },
    "mandya": {
        "name": "Mandya",
        "division": "Mysuru",
        "area_sqkm": 4961.0,
        "center": [76.8951, 12.5218],
        "bbox": [76.30, 12.20, 77.30, 13.05],
        "coords": [[76.30, 12.20], [77.30, 12.20], [77.30, 13.05], [76.30, 13.05], [76.30, 12.20]]
    },
    "hassan": {
        "name": "Hassan",
        "division": "Mysuru",
        "area_sqkm": 6814.0,
        "center": [76.1004, 13.0033],
        "bbox": [75.55, 12.50, 76.65, 13.55],
        "coords": [[75.55, 12.50], [76.65, 12.50], [76.65, 13.55], [75.55, 13.55], [75.55, 12.50]]
    },
    "kodagu": {
        "name": "Kodagu (Coorg)",
        "division": "Mysuru",
        "area_sqkm": 4102.0,
        "center": [75.8069, 12.3375],
        "bbox": [75.35, 11.90, 76.15, 12.85],
        "coords": [[75.35, 11.90], [76.15, 11.90], [76.15, 12.85], [75.35, 12.85], [75.35, 11.90]]
    },
    "chikkamagaluru": {
        "name": "Chikkamagaluru",
        "division": "Mysuru",
        "area_sqkm": 7201.0,
        "center": [75.7754, 13.3153],
        "bbox": [75.05, 12.90, 76.35, 13.90],
        "coords": [[75.05, 12.90], [76.35, 12.90], [76.35, 13.90], [75.05, 13.90], [75.05, 12.90]]
    },
    "udupi": {
        "name": "Udupi",
        "division": "Mysuru",
        "area_sqkm": 3880.0,
        "center": [74.7421, 13.3409],
        "bbox": [74.55, 13.05, 75.20, 13.90],
        "coords": [[74.55, 13.05], [75.20, 13.05], [75.20, 13.90], [74.55, 13.90], [74.55, 13.05]]
    },
    "dakshina_kannada": {
        "name": "Dakshina Kannada",
        "division": "Mysuru",
        "area_sqkm": 4866.0,
        "center": [75.0500, 12.8700],
        "bbox": [74.75, 12.45, 75.60, 13.25],
        "coords": [[74.75, 12.45], [75.60, 12.45], [75.60, 13.25], [74.75, 13.25], [74.75, 12.45]]
    },

    # Belagavi Division (7)
    "belagavi": {
        "name": "Belagavi",
        "division": "Belagavi",
        "area_sqkm": 13415.0,
        "center": [74.4977, 15.8497],
        "bbox": [74.08, 15.35, 75.40, 16.95],
        "coords": [[74.08, 15.35], [75.40, 15.35], [75.40, 16.95], [74.08, 16.95], [74.08, 15.35]]
    },
    "bagalkote": {
        "name": "Bagalkote",
        "division": "Belagavi",
        "area_sqkm": 6575.0,
        "center": [75.6615, 16.1691],
        "bbox": [75.05, 15.80, 76.35, 16.60],
        "coords": [[75.05, 15.80], [76.35, 15.80], [76.35, 16.60], [75.05, 16.60], [75.05, 15.80]]
    },
    "vijayapura": {
        "name": "Vijayapura",
        "division": "Belagavi",
        "area_sqkm": 10494.0,
        "center": [75.7100, 16.8302],
        "bbox": [75.05, 16.15, 76.50, 17.50],
        "coords": [[75.05, 16.15], [76.50, 16.15], [76.50, 17.50], [75.05, 17.50], [75.05, 16.15]]
    },
    "dharwad": {
        "name": "Dharwad (Hubballi)",
        "division": "Belagavi",
        "area_sqkm": 4260.0,
        "center": [75.0854, 15.3647],
        "bbox": [74.80, 15.05, 75.45, 15.70],
        "coords": [[74.80, 15.05], [75.45, 15.05], [75.45, 15.70], [74.80, 15.70], [74.80, 15.05]]
    },
    "gadag": {
        "name": "Gadag",
        "division": "Belagavi",
        "area_sqkm": 4656.0,
        "center": [75.6333, 15.4167],
        "bbox": [75.25, 14.90, 76.05, 15.90],
        "coords": [[75.25, 14.90], [76.05, 14.90], [76.05, 15.90], [75.25, 15.90], [75.25, 14.90]]
    },
    "haveri": {
        "name": "Haveri",
        "division": "Belagavi",
        "area_sqkm": 4823.0,
        "center": [75.3986, 14.7970],
        "bbox": [75.00, 14.30, 75.85, 15.10],
        "coords": [[75.00, 14.30], [75.85, 14.30], [75.85, 15.10], [75.00, 15.10], [75.00, 14.30]]
    },
    "uttara_kannada": {
        "name": "Uttara Kannada (Karwar)",
        "division": "Belagavi",
        "area_sqkm": 10291.0,
        "center": [74.4500, 14.7950],
        "bbox": [74.10, 13.90, 75.10, 15.55],
        "coords": [[74.10, 13.90], [75.10, 13.90], [75.10, 15.55], [74.10, 15.55], [74.10, 13.90]]
    },

    # Kalaburagi Division (7)
    "kalaburagi": {
        "name": "Kalaburagi",
        "division": "Kalaburagi",
        "area_sqkm": 10951.0,
        "center": [76.8343, 17.3297],
        "bbox": [76.05, 16.70, 77.65, 17.75],
        "coords": [[76.05, 16.70], [77.65, 16.70], [77.65, 17.75], [76.05, 17.75], [76.05, 16.70]]
    },
    "bidar": {
        "name": "Bidar",
        "division": "Kalaburagi",
        "area_sqkm": 5448.0,
        "center": [77.5199, 17.9104],
        "bbox": [76.70, 17.55, 77.70, 18.45],
        "coords": [[76.70, 17.55], [77.70, 17.55], [77.70, 18.45], [76.70, 18.45], [76.70, 17.55]]
    },
    "yadgir": {
        "name": "Yadgir",
        "division": "Kalaburagi",
        "area_sqkm": 5270.0,
        "center": [77.1400, 16.7700],
        "bbox": [76.40, 16.20, 77.45, 17.00],
        "coords": [[76.40, 16.20], [77.45, 16.20], [77.45, 17.00], [76.40, 17.00], [76.40, 16.20]]
    },
    "raichur": {
        "name": "Raichur",
        "division": "Kalaburagi",
        "area_sqkm": 8427.0,
        "center": [77.3463, 16.2076],
        "bbox": [76.55, 15.80, 77.60, 16.60],
        "coords": [[76.55, 15.80], [77.60, 15.80], [77.60, 16.60], [76.55, 16.60], [76.55, 15.80]]
    },
    "koppal": {
        "name": "Koppal",
        "division": "Kalaburagi",
        "area_sqkm": 5559.0,
        "center": [76.1554, 15.3456],
        "bbox": [75.75, 15.10, 76.60, 16.00],
        "coords": [[75.75, 15.10], [76.60, 15.10], [76.60, 16.00], [75.75, 16.00], [75.75, 15.10]]
    },
    "ballari": {
        "name": "Ballari",
        "division": "Kalaburagi",
        "area_sqkm": 4252.0,
        "center": [76.9214, 15.1394],
        "bbox": [76.50, 14.80, 77.25, 15.75],
        "coords": [[76.50, 14.80], [77.25, 14.80], [77.25, 15.75], [76.50, 15.75], [76.50, 14.80]]
    },
    "vijayanagara": {
        "name": "Vijayanagara (Hospet)",
        "division": "Kalaburagi",
        "area_sqkm": 5644.0,
        "center": [76.3909, 15.2689],
        "bbox": [75.80, 14.50, 76.60, 15.50],
        "coords": [[75.80, 14.50], [76.60, 14.50], [76.60, 15.50], [75.80, 15.50], [75.80, 14.50]]
    }
}

# -----------------------------------------------------------------------------
# 2. Statewide Monitoring Risk Stations & Built-up Transformation Marks
# -----------------------------------------------------------------------------
STATEWIDE_STATIONS: List[Dict[str, Any]] = [
    # Bengaluru Urban
    {"station_id": "BLR-WHI-002", "district_id": "bengaluru", "district_name": "Bengaluru Urban", "station_name": "Whitefield / ITPL Outskirts", "coordinates": [77.7499, 12.9698], "zone": "East Tech Corridor", "risk_score": 0.89, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "IT Corridor Sprawl"},
    {"station_id": "BLR-DEV-001", "district_id": "bengaluru", "district_name": "Bengaluru Urban", "station_name": "Devanahalli / Airport Expansion", "coordinates": [77.7126, 13.2483], "zone": "North Peri-Urban", "risk_score": 0.85, "risk_level": "HIGH", "current_class": "Bare/Sparse land", "predicted_class_3yr": "Built-up", "dominant_driver": "Aviation Infrastructure"},
    {"station_id": "BLR-BEL-007", "district_id": "bengaluru", "district_name": "Bengaluru Urban", "station_name": "Bellandur-Varthur Wetland Buffer", "coordinates": [77.6741, 12.9362], "zone": "Wetland Ecology", "risk_score": 0.91, "risk_level": "HIGH", "current_class": "Water", "predicted_class_3yr": "Built-up", "dominant_driver": "Buffer Encroachment"},
    {"station_id": "BLR-SAR-003", "district_id": "bengaluru", "district_name": "Bengaluru Urban", "station_name": "Sarjapur / Dommasandra Zone", "coordinates": [77.7801, 12.8622], "zone": "South-East Expansion", "risk_score": 0.90, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Residential High-Rise Sprawl"},

    # Bengaluru Rural
    {"station_id": "BLR-R-HOS-001", "district_id": "bengaluru_rural", "district_name": "Bengaluru Rural", "station_name": "Hosakote Auto & Logistics Corridor", "coordinates": [77.7980, 13.0710], "zone": "Logistics Belt", "risk_score": 0.84, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Highway Logistics Warehouses"},
    {"station_id": "BLR-R-NEL-002", "district_id": "bengaluru_rural", "district_name": "Bengaluru Rural", "station_name": "Nelamangala Highway Transit Node", "coordinates": [77.3820, 13.0980], "zone": "North-West Transit", "risk_score": 0.72, "risk_level": "MEDIUM", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Industrial Ribbon Sprawl"},

    # Ramanagara
    {"station_id": "RAM-BID-001", "district_id": "ramanagara", "district_name": "Ramanagara", "station_name": "Bidadi KIADB Industrial Zone", "coordinates": [77.3850, 12.7950], "zone": "Automobile Manufacturing", "risk_score": 0.82, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Auto Component Cluster"},
    {"station_id": "RAM-CHN-002", "district_id": "ramanagara", "district_name": "Ramanagara", "station_name": "Channapatna Expressway Fringe", "coordinates": [77.2050, 12.6510], "zone": "Expressway Corridor", "risk_score": 0.68, "risk_level": "MEDIUM", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Expressway Linear Sprawl"},

    # Chikkaballapur
    {"station_id": "CKB-NND-001", "district_id": "chikkaballapur", "district_name": "Chikkaballapur", "station_name": "Nandi Hills Ecological Buffer", "coordinates": [77.6830, 13.3700], "zone": "Eco-Sensitive Hill Buffer", "risk_score": 0.79, "risk_level": "HIGH", "current_class": "Grassland", "predicted_class_3yr": "Built-up", "dominant_driver": "Resort & Villa Development"},
    {"station_id": "CKB-GBN-002", "district_id": "chikkaballapur", "district_name": "Chikkaballapur", "station_name": "Gauribidanur Industrial Area", "coordinates": [77.5180, 13.6120], "zone": "North Manufacturing", "risk_score": 0.65, "risk_level": "MEDIUM", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Manufacturing Expansion"},

    # Kolar
    {"station_id": "KLR-MLR-001", "district_id": "kolar", "district_name": "Kolar", "station_name": "Malur Industrial Logistics Corridor", "coordinates": [77.9380, 13.0030], "zone": "Automobile Corridor", "risk_score": 0.81, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Auto Park Development"},
    {"station_id": "KLR-KGF-002", "district_id": "kolar", "district_name": "Kolar", "station_name": "KGF Solar & Industrial Buffer", "coordinates": [78.2710, 12.9600], "zone": "Reclaimed Mining Zone", "risk_score": 0.58, "risk_level": "MEDIUM", "current_class": "Bare/Sparse land", "predicted_class_3yr": "Built-up", "dominant_driver": "Industrial Park Reuse"},

    # Tumakuru
    {"station_id": "TMK-VAS-001", "district_id": "tumakuru", "district_name": "Tumakuru", "station_name": "Vasanthanarasapura Mega Industrial Node", "coordinates": [77.0150, 13.4320], "zone": "CBIC Industrial Smart City", "risk_score": 0.88, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Mega Industrial Node"},
    {"station_id": "TMK-PVG-002", "district_id": "tumakuru", "district_name": "Tumakuru", "station_name": "Pavagada Solar Park Fringe", "coordinates": [77.2800, 14.1000], "zone": "Solar Energy Belt", "risk_score": 0.83, "risk_level": "HIGH", "current_class": "Bare/Sparse land", "predicted_class_3yr": "Built-up", "dominant_driver": "Renewable Infrastructure"},

    # Chitradurga
    {"station_id": "CTA-CLK-001", "district_id": "chitradurga", "district_name": "Chitradurga", "station_name": "Challakere Science City (DRDO/IISc ATR)", "coordinates": [76.6500, 14.3120], "zone": "Aeronautical Test Range", "risk_score": 0.76, "risk_level": "HIGH", "current_class": "Grassland", "predicted_class_3yr": "Built-up", "dominant_driver": "Strategic Research Facility"},

    # Davanagere
    {"station_id": "DVG-HAR-001", "district_id": "davanagere", "district_name": "Davanagere", "station_name": "Harihara Tungabhadra Industrial Bank", "coordinates": [75.8050, 14.5120], "zone": "Riverfront Industrial", "risk_score": 0.64, "risk_level": "MEDIUM", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Agro-Textile Processing"},

    # Shivamogga
    {"station_id": "SHV-BHD-001", "district_id": "shivamogga", "district_name": "Shivamogga", "station_name": "Bhadravati Steel & Paper Buffer", "coordinates": [75.7120, 13.8450], "zone": "Heavy Industry Fringe", "risk_score": 0.69, "risk_level": "MEDIUM", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Industrial Sprawl"},
    {"station_id": "SHV-SHR-002", "district_id": "shivamogga", "district_name": "Shivamogga", "station_name": "Sharavathi Valley Ecological Buffer", "coordinates": [74.8820, 14.1500], "zone": "Western Ghats Catchment", "risk_score": 0.86, "risk_level": "HIGH", "current_class": "Tree/Forest", "predicted_class_3yr": "Built-up", "dominant_driver": "Plantation Encroachment"},

    # Mysuru
    {"station_id": "MYS-HEB-001", "district_id": "mysuru", "district_name": "Mysuru", "station_name": "Hebbal Industrial Area & Ring Road", "coordinates": [76.6020, 12.3550], "zone": "Tech & Manufacturing Corridor", "risk_score": 0.86, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "KIADB Electronic Cluster"},
    {"station_id": "MYS-NAN-002", "district_id": "mysuru", "district_name": "Mysuru", "station_name": "Nanjangud Industrial Growth Center", "coordinates": [76.6780, 12.1200], "zone": "Textile & Pharma Belt", "risk_score": 0.80, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Industrial Conversion"},

    # Chamarajanagar
    {"station_id": "CRN-GND-001", "district_id": "chamarajanagar", "district_name": "Chamarajanagar", "station_name": "Gundlupet Bandipur Eco-Buffer", "coordinates": [76.6850, 11.8100], "zone": "Wildlife Sanctuary Buffer", "risk_score": 0.88, "risk_level": "HIGH", "current_class": "Tree/Forest", "predicted_class_3yr": "Built-up", "dominant_driver": "Commercial Resort Sprawl"},

    # Mandya
    {"station_id": "MND-SRI-001", "district_id": "mandya", "district_name": "Mandya", "station_name": "Srirangapatna Cauvery Heritage Fringe", "coordinates": [76.6950, 12.4180], "zone": "Heritage Agri Basin", "risk_score": 0.82, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Expressway Ribbon Sprawl"},

    # Hassan
    {"station_id": "HSN-SKL-001", "district_id": "hassan", "district_name": "Hassan", "station_name": "Sakleshpur Western Ghats Transition", "coordinates": [75.7820, 12.9450], "zone": "Ghats Hill Fringe", "risk_score": 0.83, "risk_level": "HIGH", "current_class": "Tree/Forest", "predicted_class_3yr": "Built-up", "dominant_driver": "Tourism & Highway Widening"},

    # Kodagu
    {"station_id": "KDG-MDK-001", "district_id": "kodagu", "district_name": "Kodagu (Coorg)", "station_name": "Madikeri Hill Ridge Eco-Zone", "coordinates": [75.7350, 12.4250], "zone": "Cauvery River Origin", "risk_score": 0.89, "risk_level": "HIGH", "current_class": "Tree/Forest", "predicted_class_3yr": "Built-up", "dominant_driver": "Resort Expansion & Landslide Risk"},

    # Chikkamagaluru
    {"station_id": "CKM-BHD-001", "district_id": "chikkamagaluru", "district_name": "Chikkamagaluru", "station_name": "Bhadra Wildlife Sanctuary Edge", "coordinates": [75.6450, 13.6850], "zone": "Shola-Forest Buffer", "risk_score": 0.87, "risk_level": "HIGH", "current_class": "Tree/Forest", "predicted_class_3yr": "Built-up", "dominant_driver": "Coffee Estate Clearing"},

    # Udupi
    {"station_id": "UDP-MAL-001", "district_id": "udupi", "district_name": "Udupi", "station_name": "Malpe Port & Coastal Regulation Zone", "coordinates": [74.7020, 13.3550], "zone": "Coastal CRZ-1 Buffer", "risk_score": 0.84, "risk_level": "HIGH", "current_class": "Water", "predicted_class_3yr": "Built-up", "dominant_driver": "Port Logistics & Reclamation"},
    {"station_id": "UDP-MNP-002", "district_id": "udupi", "district_name": "Udupi", "station_name": "Manipal University Town Periphery", "coordinates": [74.7920, 13.3520], "zone": "Higher Ed Urban Nexus", "risk_score": 0.81, "risk_level": "HIGH", "current_class": "Grassland", "predicted_class_3yr": "Built-up", "dominant_driver": "Institutional Urban Density"},

    # Dakshina Kannada
    {"station_id": "DKN-MSE-001", "district_id": "dakshina_kannada", "district_name": "Dakshina Kannada", "station_name": "Mangaluru SEZ & Petrochemical Complex", "coordinates": [74.8350, 12.9650], "zone": "Port-Industrial Zone", "risk_score": 0.91, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Heavy Industrial Processing"},
    {"station_id": "DKN-BNT-002", "district_id": "dakshina_kannada", "district_name": "Dakshina Kannada", "station_name": "Bantwal Netravati River Corridor", "coordinates": [75.0320, 12.8920], "zone": "Riverfront Urban Sprawl", "risk_score": 0.78, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Sand Mining & Urban Sprawl"},

    # Belagavi
    {"station_id": "BEL-AUT-001", "district_id": "belagavi", "district_name": "Belagavi", "station_name": "Auto Nagar & Precision Engineering Hub", "coordinates": [74.5420, 15.8650], "zone": "Precision Foundry Belt", "risk_score": 0.85, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Aerospace & Foundry Expansion"},
    {"station_id": "BEL-GOK-002", "district_id": "belagavi", "district_name": "Belagavi", "station_name": "Gokak Sugar-Distillery Industrial Basin", "coordinates": [74.8250, 16.1680], "zone": "Ghataprabha Basin", "risk_score": 0.69, "risk_level": "MEDIUM", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Sugar Factory Expansion"},

    # Bagalkote
    {"station_id": "BGK-ALM-001", "district_id": "bagalkote", "district_name": "Bagalkote", "station_name": "Almatti Dam Reservoir Catchment Buffer", "coordinates": [75.8820, 16.3250], "zone": "Krishna River Submergence Edge", "risk_score": 0.81, "risk_level": "HIGH", "current_class": "Water", "predicted_class_3yr": "Built-up", "dominant_driver": "Dam Backwater Rehabilitation"},

    # Vijayapura
    {"station_id": "BJP-BYP-001", "district_id": "vijayapura", "district_name": "Vijayapura", "station_name": "Vijayapura National Highway Bypass", "coordinates": [75.7420, 16.8450], "zone": "Dryland Cold Storage Belt", "risk_score": 0.74, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Horticulture Warehousing"},

    # Dharwad
    {"station_id": "DHW-TTC-001", "district_id": "dharwad", "district_name": "Dharwad (Hubballi)", "station_name": "Hubballi-Dharwad BRTS Transit Corridor", "coordinates": [75.0420, 15.3950], "zone": "Twin-City Merge Strip", "risk_score": 0.87, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Twin-City Agglomeration Merge"},
    {"station_id": "DHW-BYP-002", "district_id": "dharwad", "district_name": "Dharwad (Hubballi)", "station_name": "Gabbur Bypass Logistics Nexus", "coordinates": [75.1480, 15.3120], "zone": "NH48 Logistics Junction", "risk_score": 0.82, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Multi-Modal Freight Hub"},

    # Gadag
    {"station_id": "GDG-WND-001", "district_id": "gadag", "district_name": "Gadag", "station_name": "Kapotagudda Wind Energy & Mineral Buffer", "coordinates": [75.7250, 15.2850], "zone": "Wind Farm Highlands", "risk_score": 0.78, "risk_level": "HIGH", "current_class": "Grassland", "predicted_class_3yr": "Built-up", "dominant_driver": "Renewable Wind Turbines"},

    # Haveri
    {"station_id": "HVR-BYD-001", "district_id": "haveri", "district_name": "Haveri", "station_name": "Byadagi APMC Mega Spice Commercial Yard", "coordinates": [75.4850, 14.6750], "zone": "Agricultural Trade Hub", "risk_score": 0.75, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Spice Market Processing"},

    # Uttara Kannada
    {"station_id": "UKN-SBR-001", "district_id": "uttara_kannada", "district_name": "Uttara Kannada (Karwar)", "station_name": "Karwar Project Seabird Naval Base Perimeter", "coordinates": [74.1550, 14.7850], "zone": "Naval Defense Buffer", "risk_score": 0.89, "risk_level": "HIGH", "current_class": "Tree/Forest", "predicted_class_3yr": "Built-up", "dominant_driver": "Naval Expansion Infrastructure"},
    {"station_id": "UKN-DND-002", "district_id": "uttara_kannada", "district_name": "Uttara Kannada (Karwar)", "station_name": "Dandeli Kali River Eco-Tourism Fringe", "coordinates": [74.6250, 15.2420], "zone": "Tiger Reserve Eco-Zone", "risk_score": 0.85, "risk_level": "HIGH", "current_class": "Tree/Forest", "predicted_class_3yr": "Built-up", "dominant_driver": "Eco-Tourism Resort Sprawl"},

    # Kalaburagi
    {"station_id": "KLB-CMT-001", "district_id": "kalaburagi", "district_name": "Kalaburagi", "station_name": "Sedam-Wadi Cement & Limestone Basin", "coordinates": [77.1250, 17.1550], "zone": "Extractive Cement Belt", "risk_score": 0.88, "risk_level": "HIGH", "current_class": "Bare/Sparse land", "predicted_class_3yr": "Built-up", "dominant_driver": "Heavy Limestone Mining"},
    {"station_id": "KLB-RNG-002", "district_id": "kalaburagi", "district_name": "Kalaburagi", "station_name": "Kalaburagi Ring Road University Fringe", "coordinates": [76.8650, 17.3480], "zone": "Regional Capital Sprawl", "risk_score": 0.81, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Urban Expansion"},

    # Bidar
    {"station_id": "BDR-AIR-001", "district_id": "bidar", "district_name": "Bidar", "station_name": "Bidar Air Force Base & Industrial Outskirts", "coordinates": [77.4850, 17.9250], "zone": "Northern Plateau Frontier", "risk_score": 0.78, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Interstate Freight Corridors"},

    # Yadgir
    {"station_id": "YDG-KAD-001", "district_id": "yadgir", "district_name": "Yadgir", "station_name": "Kadechur-Badiyal Bulk Drug Industrial City", "coordinates": [77.0850, 16.6450], "zone": "Pharma Mega Park", "risk_score": 0.86, "risk_level": "HIGH", "current_class": "Bare/Sparse land", "predicted_class_3yr": "Built-up", "dominant_driver": "Pharma Park Construction"},

    # Raichur
    {"station_id": "RCH-RTP-001", "district_id": "raichur", "district_name": "Raichur", "station_name": "Shaktinagar RTPS Thermal Power Basin", "coordinates": [77.3850, 16.3550], "zone": "Thermal Energy Hub", "risk_score": 0.85, "risk_level": "HIGH", "current_class": "Bare/Sparse land", "predicted_class_3yr": "Built-up", "dominant_driver": "Power Infrastructure"},

    # Koppal
    {"station_id": "KPL-TOY-001", "district_id": "koppal", "district_name": "Koppal", "station_name": "Koppal Toy Manufacturing Cluster", "coordinates": [76.1250, 15.3620], "zone": "Special Manufacturing Cluster", "risk_score": 0.84, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Toy Cluster Manufacturing"},

    # Ballari
    {"station_id": "BLI-SND-001", "district_id": "ballari", "district_name": "Ballari", "station_name": "Sandur Open-Cast Iron Ore Mining Frontier", "coordinates": [76.5450, 15.0850], "zone": "Iron Ore Mining Zone", "risk_score": 0.94, "risk_level": "HIGH", "current_class": "Tree/Forest", "predicted_class_3yr": "Built-up", "dominant_driver": "Open-Cast Iron Ore Mining"},
    {"station_id": "BLI-TOR-002", "district_id": "ballari", "district_name": "Ballari", "station_name": "Toranagallu JSW Steel Peripheral Zone", "coordinates": [76.6720, 15.1950], "zone": "Mega Steel Plant Fringe", "risk_score": 0.90, "risk_level": "HIGH", "current_class": "Cropland", "predicted_class_3yr": "Built-up", "dominant_driver": "Steel Plant Expansion"},

    # Vijayanagara
    {"station_id": "VJN-HOS-001", "district_id": "vijayanagara", "district_name": "Vijayanagara (Hospet)", "station_name": "Hosapete TB Dam Spillway Buffer", "coordinates": [76.3650, 15.2850], "zone": "Tungabhadra Reservoir Buffer", "risk_score": 0.86, "risk_level": "HIGH", "current_class": "Water", "predicted_class_3yr": "Built-up", "dominant_driver": "Reservoir Water Spread Encroachment"},
    {"station_id": "VJN-KML-002", "district_id": "vijayanagara", "district_name": "Vijayanagara (Hospet)", "station_name": "Kamalapura Hampi UNESCO Protected Perimeter", "coordinates": [76.4820, 15.3180], "zone": "UNESCO World Heritage Zone", "risk_score": 0.89, "risk_level": "HIGH", "current_class": "Bare/Sparse land", "predicted_class_3yr": "Built-up", "dominant_driver": "Unauthorized Tourism Construction"}
]

# -----------------------------------------------------------------------------
# 3. Spatial Hotspot Polygons across Karnataka Districts
# -----------------------------------------------------------------------------
STATEWIDE_HOTSPOTS: List[Dict[str, Any]] = [
    # Bengaluru Urban
    {"code": "HOT-BLR-001", "district_id": "bengaluru", "district_name": "Bengaluru Urban", "name": "East Peripheral Tech Corridor Hotspot", "level": "HIGH", "avg_risk_score": 0.885, "area_hectares": 1850.0, "dominant_transition": "Cropland -> Built-up", "coords": [[77.730, 12.840], [77.800, 12.840], [77.810, 12.980], [77.730, 12.980], [77.730, 12.840]]},
    {"code": "HOT-BLR-002", "district_id": "bengaluru", "district_name": "Bengaluru Urban", "name": "North Airport Expansion Frontier Hotspot", "level": "HIGH", "avg_risk_score": 0.842, "area_hectares": 2400.0, "dominant_transition": "Bare/Sparse land -> Built-up", "coords": [[77.580, 13.080], [77.730, 13.080], [77.740, 13.260], [77.580, 13.260], [77.580, 13.080]]},
    {"code": "HOT-BLR-003", "district_id": "bengaluru", "district_name": "Bengaluru Urban", "name": "Bellandur-Varthur Wetland Buffer Hotspot", "level": "HIGH", "avg_risk_score": 0.913, "area_hectares": 980.0, "dominant_transition": "Water Buffer -> Built-up", "coords": [[77.650, 12.920], [77.710, 12.920], [77.710, 12.960], [77.650, 12.960], [77.650, 12.920]]},

    # Mysuru
    {"code": "HOT-MYS-001", "district_id": "mysuru", "district_name": "Mysuru", "name": "Hebbal-Koorgalli KIADB Tech Corridor Hotspot", "level": "HIGH", "avg_risk_score": 0.865, "area_hectares": 1420.0, "dominant_transition": "Cropland -> Built-up", "coords": [[76.570, 12.330], [76.630, 12.330], [76.630, 12.380], [76.570, 12.380], [76.570, 12.330]]},
    {"code": "HOT-MYS-002", "district_id": "mysuru", "district_name": "Mysuru", "name": "Nanjangud Industrial Growth Hotspot", "level": "HIGH", "avg_risk_score": 0.812, "area_hectares": 1100.0, "dominant_transition": "Cropland -> Built-up", "coords": [[76.650, 12.090], [76.710, 12.090], [76.710, 12.150], [76.650, 12.150], [76.650, 12.090]]},

    # Belagavi
    {"code": "HOT-BEL-001", "district_id": "belagavi", "district_name": "Belagavi", "name": "Belagavi Auto-Hub & Foundry Industrial Hotspot", "level": "HIGH", "avg_risk_score": 0.854, "area_hectares": 1650.0, "dominant_transition": "Cropland -> Built-up", "coords": [[74.500, 15.830], [74.580, 15.830], [74.580, 15.900], [74.500, 15.900], [74.500, 15.830]]},

    # Ballari
    {"code": "HOT-BLI-001", "district_id": "ballari", "district_name": "Ballari", "name": "Sandur Iron Ore Mining Encroachment Hotspot", "level": "HIGH", "avg_risk_score": 0.942, "area_hectares": 3200.0, "dominant_transition": "Tree/Forest -> Built-up", "coords": [[76.500, 15.040], [76.590, 15.040], [76.590, 15.130], [76.500, 15.130], [76.500, 15.040]]},
    {"code": "HOT-BLI-002", "district_id": "ballari", "district_name": "Ballari", "name": "Toranagallu JSW Steel Mega Complex Hotspot", "level": "HIGH", "avg_risk_score": 0.905, "area_hectares": 2800.0, "dominant_transition": "Cropland -> Built-up", "coords": [[76.630, 15.160], [76.710, 15.160], [76.710, 15.230], [76.630, 15.230], [76.630, 15.160]]},

    # Dakshina Kannada
    {"code": "HOT-DKN-001", "district_id": "dakshina_kannada", "district_name": "Dakshina Kannada", "name": "Mangaluru MSEZ Coastal Industrial Hotspot", "level": "HIGH", "avg_risk_score": 0.912, "area_hectares": 1950.0, "dominant_transition": "Cropland -> Built-up", "coords": [[74.800, 12.930], [74.870, 12.930], [74.870, 13.000], [74.800, 13.000], [74.800, 12.930]]},

    # Udupi
    {"code": "HOT-UDP-001", "district_id": "udupi", "district_name": "Udupi", "name": "Malpe Estuary & CRZ Reclamation Hotspot", "level": "HIGH", "avg_risk_score": 0.845, "area_hectares": 890.0, "dominant_transition": "Water -> Built-up", "coords": [[74.680, 13.330], [74.730, 13.330], [74.730, 13.380], [74.680, 13.380], [74.680, 13.330]]},

    # Tumakuru
    {"code": "HOT-TMK-001", "district_id": "tumakuru", "district_name": "Tumakuru", "name": "Vasanthanarasapura Smart City Industrial Hotspot", "level": "HIGH", "avg_risk_score": 0.884, "area_hectares": 2600.0, "dominant_transition": "Cropland -> Built-up", "coords": [[76.970, 13.390], [77.060, 13.390], [77.060, 13.470], [76.970, 13.470], [76.970, 13.390]]},

    # Dharwad
    {"code": "HOT-DHW-001", "district_id": "dharwad", "district_name": "Dharwad (Hubballi)", "name": "Hubballi-Dharwad BRTS Transit Hotspot", "level": "HIGH", "avg_risk_score": 0.871, "area_hectares": 1780.0, "dominant_transition": "Cropland -> Built-up", "coords": [[75.000, 15.360], [75.080, 15.360], [75.080, 15.430], [75.000, 15.430], [75.000, 15.360]]},

    # Kalaburagi
    {"code": "HOT-KLB-001", "district_id": "kalaburagi", "district_name": "Kalaburagi", "name": "Sedam-Wadi Limestone Quarrying Hotspot", "level": "HIGH", "avg_risk_score": 0.880, "area_hectares": 2400.0, "dominant_transition": "Bare/Sparse land -> Built-up", "coords": [[77.080, 17.110], [77.170, 17.110], [77.170, 17.190], [77.080, 17.190], [77.080, 17.110]]},

    # Kodagu
    {"code": "HOT-KDG-001", "district_id": "kodagu", "district_name": "Kodagu (Coorg)", "name": "Madikeri Hill Ridge Eco-Tourism Hotspot", "level": "HIGH", "avg_risk_score": 0.892, "area_hectares": 950.0, "dominant_transition": "Tree/Forest -> Built-up", "coords": [[75.700, 12.390], [75.770, 12.390], [75.770, 12.450], [75.700, 12.450], [75.700, 12.390]]},

    # Vijayanagara
    {"code": "HOT-VJN-001", "district_id": "vijayanagara", "district_name": "Vijayanagara (Hospet)", "name": "Hampi UNESCO Perimeter Buffer Hotspot", "level": "HIGH", "avg_risk_score": 0.895, "area_hectares": 1250.0, "dominant_transition": "Bare/Sparse land -> Built-up", "coords": [[76.440, 15.290], [76.520, 15.290], [76.520, 15.350], [76.440, 15.350], [76.440, 15.290]]},

    # Uttara Kannada
    {"code": "HOT-UKN-001", "district_id": "uttara_kannada", "district_name": "Uttara Kannada (Karwar)", "name": "Karwar Naval Base Coastal Expansion Hotspot", "level": "HIGH", "avg_risk_score": 0.890, "area_hectares": 1500.0, "dominant_transition": "Tree/Forest -> Built-up", "coords": [[74.120, 14.750], [74.190, 14.750], [74.190, 14.820], [74.120, 14.820], [74.120, 14.750]]}
]

# -----------------------------------------------------------------------------
# 4. Statewide Verified Transformation Events (KRL- Series)
# -----------------------------------------------------------------------------
STATEWIDE_EVENTS: List[Dict[str, Any]] = [
    # Bengaluru Urban
    {"event_code": "KRL-BLR-0001", "district_id": "bengaluru", "district_name": "Bengaluru Urban", "coordinates": [77.7499, 12.9698], "previous_class": "Cropland", "current_class": "Built-up", "change_type": "sudden", "persistence_level": "persistent", "confidence": 0.94, "severity": 0.85, "trajectory": ["2022: Cropland", "2024: Bare", "2026: Built-up"], "first_detected_date": "2023-04-12"},
    {"event_code": "KRL-BLR-0002", "district_id": "bengaluru", "district_name": "Bengaluru Urban", "coordinates": [77.7126, 13.2483], "previous_class": "Bare/Sparse land", "current_class": "Built-up", "change_type": "gradual", "persistence_level": "persistent", "confidence": 0.91, "severity": 0.78, "trajectory": ["2022: Bare", "2024: Bare", "2026: Built-up"], "first_detected_date": "2024-01-20"},
    {"event_code": "KRL-BLR-0003", "district_id": "bengaluru", "district_name": "Bengaluru Urban", "coordinates": [77.6741, 12.9362], "previous_class": "Water", "current_class": "Built-up", "change_type": "sudden", "persistence_level": "persistent", "confidence": 0.96, "severity": 0.95, "trajectory": ["2022: Water", "2024: Bare", "2026: Built-up"], "first_detected_date": "2023-11-15"},

    # Mysuru
    {"event_code": "KRL-MYS-0001", "district_id": "mysuru", "district_name": "Mysuru", "coordinates": [76.6020, 12.3550], "previous_class": "Cropland", "current_class": "Built-up", "change_type": "gradual", "persistence_level": "persistent", "confidence": 0.92, "severity": 0.81, "trajectory": ["2022: Cropland", "2024: Cropland", "2026: Built-up"], "first_detected_date": "2024-03-10"},
    {"event_code": "KRL-MYS-0002", "district_id": "mysuru", "district_name": "Mysuru", "coordinates": [76.6780, 12.1200], "previous_class": "Cropland", "current_class": "Built-up", "change_type": "sudden", "persistence_level": "persistent", "confidence": 0.89, "severity": 0.77, "trajectory": ["2022: Cropland", "2025: Built-up", "2026: Built-up"], "first_detected_date": "2025-01-18"},

    # Belagavi
    {"event_code": "KRL-BEL-0001", "district_id": "belagavi", "district_name": "Belagavi", "coordinates": [74.5420, 15.8650], "previous_class": "Cropland", "current_class": "Built-up", "change_type": "gradual", "persistence_level": "persistent", "confidence": 0.91, "severity": 0.80, "trajectory": ["2022: Cropland", "2024: Bare", "2026: Built-up"], "first_detected_date": "2024-05-22"},

    # Ballari
    {"event_code": "KRL-BLI-0001", "district_id": "ballari", "district_name": "Ballari", "coordinates": [76.5450, 15.0850], "previous_class": "Tree/Forest", "current_class": "Built-up", "change_type": "sudden", "persistence_level": "persistent", "confidence": 0.97, "severity": 0.98, "trajectory": ["2022: Forest", "2023: Bare", "2026: Built-up"], "first_detected_date": "2023-02-14"},
    {"event_code": "KRL-BLI-0002", "district_id": "ballari", "district_name": "Ballari", "coordinates": [76.6720, 15.1950], "previous_class": "Cropland", "current_class": "Built-up", "change_type": "gradual", "persistence_level": "persistent", "confidence": 0.93, "severity": 0.88, "trajectory": ["2022: Cropland", "2024: Bare", "2026: Built-up"], "first_detected_date": "2024-06-11"},

    # Dakshina Kannada
    {"event_code": "KRL-DKN-0001", "district_id": "dakshina_kannada", "district_name": "Dakshina Kannada", "coordinates": [74.8350, 12.9650], "previous_class": "Cropland", "current_class": "Built-up", "change_type": "sudden", "persistence_level": "persistent", "confidence": 0.95, "severity": 0.91, "trajectory": ["2022: Cropland", "2024: Built-up", "2026: Built-up"], "first_detected_date": "2024-02-28"},

    # Tumakuru
    {"event_code": "KRL-TMK-0001", "district_id": "tumakuru", "district_name": "Tumakuru", "coordinates": [77.0150, 13.4320], "previous_class": "Cropland", "current_class": "Built-up", "change_type": "sudden", "persistence_level": "persistent", "confidence": 0.93, "severity": 0.86, "trajectory": ["2022: Cropland", "2024: Bare", "2026: Built-up"], "first_detected_date": "2023-09-17"},

    # Udupi
    {"event_code": "KRL-UDP-0001", "district_id": "udupi", "district_name": "Udupi", "coordinates": [74.7020, 13.3550], "previous_class": "Water", "current_class": "Built-up", "change_type": "sudden", "persistence_level": "persistent", "confidence": 0.92, "severity": 0.89, "trajectory": ["2022: Water", "2024: Bare", "2026: Built-up"], "first_detected_date": "2024-04-05"},

    # Dharwad
    {"event_code": "KRL-DHW-0001", "district_id": "dharwad", "district_name": "Dharwad (Hubballi)", "coordinates": [75.0420, 15.3950], "previous_class": "Cropland", "current_class": "Built-up", "change_type": "gradual", "persistence_level": "persistent", "confidence": 0.90, "severity": 0.82, "trajectory": ["2022: Cropland", "2024: Bare", "2026: Built-up"], "first_detected_date": "2024-07-19"},

    # Kalaburagi
    {"event_code": "KRL-KLB-0001", "district_id": "kalaburagi", "district_name": "Kalaburagi", "coordinates": [77.1250, 17.1550], "previous_class": "Bare/Sparse land", "current_class": "Built-up", "change_type": "sudden", "persistence_level": "persistent", "confidence": 0.94, "severity": 0.87, "trajectory": ["2022: Bare", "2024: Bare", "2026: Built-up"], "first_detected_date": "2023-12-08"},

    # Kodagu
    {"event_code": "KRL-KDG-0001", "district_id": "kodagu", "district_name": "Kodagu (Coorg)", "coordinates": [75.7350, 12.4250], "previous_class": "Tree/Forest", "current_class": "Built-up", "change_type": "sudden", "persistence_level": "persistent", "confidence": 0.95, "severity": 0.92, "trajectory": ["2022: Forest", "2024: Bare", "2026: Built-up"], "first_detected_date": "2024-01-30"},

    # Vijayanagara
    {"event_code": "KRL-VJN-0001", "district_id": "vijayanagara", "district_name": "Vijayanagara (Hospet)", "coordinates": [76.4820, 15.3180], "previous_class": "Bare/Sparse land", "current_class": "Built-up", "change_type": "sudden", "persistence_level": "persistent", "confidence": 0.93, "severity": 0.90, "trajectory": ["2022: Bare", "2025: Bare", "2026: Built-up"], "first_detected_date": "2025-02-14"},

    # Uttara Kannada
    {"event_code": "KRL-UKN-0001", "district_id": "uttara_kannada", "district_name": "Uttara Kannada (Karwar)", "coordinates": [74.1550, 14.7850], "previous_class": "Tree/Forest", "current_class": "Built-up", "change_type": "sudden", "persistence_level": "persistent", "confidence": 0.94, "severity": 0.91, "trajectory": ["2022: Forest", "2024: Bare", "2026: Built-up"], "first_detected_date": "2024-03-22"}
]

# -----------------------------------------------------------------------------
# 5. Statewide Early Warning Alert Triggers
# -----------------------------------------------------------------------------
STATEWIDE_ALERTS: List[Dict[str, Any]] = [
    {"trigger_id": "ALT-BLR-001", "district_id": "bengaluru", "rule_id": "RULE-WET-01", "rule_name": "Lake Buffer Wetland Encroachment", "severity": "CRITICAL", "escalation_tier": "TIER_1_CRITICAL", "station_name": "Bellandur-Varthur Wetland Buffer", "coordinates": [77.6741, 12.9362], "recipient_name": "BBMP Lake Division & KSPCB", "sms_status": "DISPATCHED"},
    {"trigger_id": "ALT-BLI-001", "district_id": "ballari", "rule_id": "RULE-MIN-02", "rule_name": "Sandur Reserve Forest Open-Cast Mining Threat", "severity": "CRITICAL", "escalation_tier": "TIER_1_CRITICAL", "station_name": "Sandur Open-Cast Iron Ore Mining Frontier", "coordinates": [76.5450, 15.0850], "recipient_name": "Deputy Commissioner Ballari & Forest Dept", "sms_status": "DISPATCHED"},
    {"trigger_id": "ALT-KDG-001", "district_id": "kodagu", "rule_id": "RULE-ECO-03", "rule_name": "Cauvery River Origin Hill Slope Clearing", "severity": "CRITICAL", "escalation_tier": "TIER_1_CRITICAL", "station_name": "Madikeri Hill Ridge Eco-Zone", "coordinates": [75.7350, 12.4250], "recipient_name": "Kodagu District Disaster Management Authority", "sms_status": "DISPATCHED"},
    {"trigger_id": "ALT-DKN-001", "district_id": "dakshina_kannada", "rule_id": "RULE-CRZ-04", "rule_name": "CRZ-1 Coastal Buffer Industrial Sprawl", "severity": "HIGH", "escalation_tier": "TIER_2_URGENT", "station_name": "Mangaluru SEZ Coastal Buffer", "coordinates": [74.8350, 12.9650], "recipient_name": "Coastal Zone Management Authority (KCZMA)", "sms_status": "DISPATCHED"},
    {"trigger_id": "ALT-TMK-001", "district_id": "tumakuru", "rule_id": "RULE-IND-05", "rule_name": "Vasanthanarasapura Farmland Rapid Depletion", "severity": "HIGH", "escalation_tier": "TIER_2_URGENT", "station_name": "Vasanthanarasapura CBIC Node", "coordinates": [77.0150, 13.4320], "recipient_name": "KIADB & Town Planning Authority Tumakuru", "sms_status": "DISPATCHED"},
    {"trigger_id": "ALT-VJN-001", "district_id": "vijayanagara", "rule_id": "RULE-HRT-06", "rule_name": "Hampi UNESCO World Heritage Buffer Threat", "severity": "CRITICAL", "escalation_tier": "TIER_1_CRITICAL", "station_name": "Kamalapura Hampi UNESCO Frontier", "coordinates": [76.4820, 15.3180], "recipient_name": "Hampi World Heritage Area Management Authority", "sms_status": "DISPATCHED"},
    {"trigger_id": "ALT-MYS-001", "district_id": "mysuru", "rule_id": "RULE-AGR-07", "rule_name": "Mysuru-Nanjangud Prime Agricultural Conversion", "severity": "HIGH", "escalation_tier": "TIER_2_URGENT", "station_name": "Nanjangud Industrial Growth Center", "coordinates": [76.6780, 12.1200], "recipient_name": "MUDA & Agriculture Department Mysuru", "sms_status": "DISPATCHED"},
    {"trigger_id": "ALT-BEL-001", "district_id": "belagavi", "rule_id": "RULE-IND-08", "rule_name": "Belagavi Auto-Nagar Farmland Conversion", "severity": "MEDIUM", "escalation_tier": "TIER_3_EVALUATION", "station_name": "Auto Nagar & Precision Engineering Hub", "coordinates": [74.5420, 15.8650], "recipient_name": "BUDA & District Industries Center Belagavi", "sms_status": "DISPATCHED"}
]


def normalize_study_area_id(area_id: Optional[str]) -> str:
    """Normalizes district key (e.g. 'bengaluru_urban' -> 'bengaluru', 'KA-MYS' -> 'mysuru')."""
    if not area_id:
        return "karnataka"
    clean = area_id.lower().strip()
    if clean in ["karnataka", "ka", "all", "statewide"]:
        return "karnataka"
    if "bengaluru_rural" in clean:
        return "bengaluru_rural"
    if "bengaluru" in clean:
        return "bengaluru"
    if "dakshina" in clean or "dkn" in clean or "mangaluru" in clean:
        return "dakshina_kannada"
    if "uttara" in clean or "ukn" in clean or "karwar" in clean:
        return "uttara_kannada"
    if "dharwad" in clean or "hubballi" in clean or "dhw" in clean:
        return "dharwad"
    if "coorg" in clean or "kodagu" in clean:
        return "kodagu"
    if "bijapur" in clean or "vijayapura" in clean:
        return "vijayapura"
    if "hospet" in clean or "vijayanagara" in clean:
        return "vijayanagara"
    if "bellary" in clean or "ballari" in clean:
        return "ballari"
    if "gulbarga" in clean or "kalaburagi" in clean:
        return "kalaburagi"
    return clean


# -----------------------------------------------------------------------------
# 5. Persistent Dynamic Statewide Registry
# -----------------------------------------------------------------------------
class StatewideRegistry:
    """
    Thread-safe, persistent registry for Karnataka statewide spatial entities.
    Holds district boundaries, active risk stations, verified change events,
    spatial hotspots, and early warning alerts. Persists auto-updates to disk.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super(StatewideRegistry, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if getattr(self, "_initialized", False):
            return
        self.stations: List[Dict[str, Any]] = list(STATEWIDE_STATIONS)
        self.hotspots: List[Dict[str, Any]] = list(STATEWIDE_HOTSPOTS)
        self.events: List[Dict[str, Any]] = list(STATEWIDE_EVENTS)
        self.alerts: List[Dict[str, Any]] = list(STATEWIDE_ALERTS)
        self.load_from_disk()
        self._initialized = True

    def load_from_disk(self):
        try:
            if os.path.exists(DYNAMIC_CACHE_FILE):
                with open(DYNAMIC_CACHE_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    existing_codes = {h["code"] for h in self.hotspots}
                    for h in data.get("hotspots", []):
                        if h.get("code") and h["code"] not in existing_codes:
                            self.hotspots.append(h)
                            existing_codes.add(h["code"])

                    existing_evs = {e["event_code"] for e in self.events}
                    for e in data.get("events", []):
                        if e.get("event_code") and e["event_code"] not in existing_evs:
                            self.events.append(e)
                            existing_evs.add(e["event_code"])

                    existing_als = {a["trigger_id"] for a in self.alerts}
                    for a in data.get("alerts", []):
                        if a.get("trigger_id") and a["trigger_id"] not in existing_als:
                            self.alerts.append(a)
                            existing_als.add(a["trigger_id"])
                    logger.info(f"Loaded dynamic statewide layers from disk ({len(self.hotspots)} hotspots, {len(self.events)} events).")
        except Exception as e:
            logger.warning(f"Could not load dynamic layers cache: {e}")

    def save_to_disk(self):
        try:
            os.makedirs(os.path.dirname(DYNAMIC_CACHE_FILE), exist_ok=True)
            with open(DYNAMIC_CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump({
                    "hotspots": self.hotspots,
                    "events": self.events,
                    "alerts": self.alerts,
                    "saved_at": datetime.datetime.utcnow().isoformat() + "Z"
                }, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save dynamic layers cache: {e}")

    def add_hotspot(self, hotspot: Dict[str, Any]) -> bool:
        with self._lock:
            existing = {h["code"] for h in self.hotspots}
            if hotspot.get("code") not in existing:
                self.hotspots.append(hotspot)
                self.save_to_disk()
                return True
            return False

    def add_event(self, event: Dict[str, Any]) -> bool:
        with self._lock:
            existing = {e["event_code"] for e in self.events}
            if event.get("event_code") not in existing:
                self.events.append(event)
                self.save_to_disk()
                return True
            return False

    def add_alert(self, alert: Dict[str, Any]) -> bool:
        with self._lock:
            existing = {a["trigger_id"] for a in self.alerts}
            if alert.get("trigger_id") not in existing:
                self.alerts.append(alert)
                self.save_to_disk()
                return True
            return False

    def get_stations(self, district_key: Optional[str] = None):
        if not district_key or district_key == "karnataka":
            return self.stations
        return [s for s in self.stations if s.get("district_id") == district_key]

    def get_hotspots(self, district_key: Optional[str] = None):
        if not district_key or district_key == "karnataka":
            return self.hotspots
        return [h for h in self.hotspots if h.get("district_id") == district_key]

    def get_events(self, district_key: Optional[str] = None):
        if not district_key or district_key == "karnataka":
            return self.events
        return [e for e in self.events if e.get("district_id") == district_key]

    def get_alerts(self, district_key: Optional[str] = None):
        if not district_key or district_key == "karnataka":
            return self.alerts
        return [a for a in self.alerts if a.get("district_id") == district_key]

statewide_registry = StatewideRegistry()


def get_statewide_vector_layers(
    epoch_year: int = 2026,
    study_area: Optional[str] = None,
    include_events: bool = True,
    include_hotspots: bool = True,
    include_risk: bool = True,
    include_alerts: bool = True
) -> Dict[str, Any]:
    """
    Builds RFC 7946 GeoJSON FeatureCollections filtered by temporal epoch and target district.
    If study_area == 'karnataka' or None, delivers all features across the state!
    Pulls dynamically from StatewideRegistry which includes auto-updated entities.
    """
    district_key = normalize_study_area_id(study_area)
    is_statewide = district_key == "karnataka"

    layers: Dict[str, Any] = {}
    feature_counts: Dict[str, int] = {}

    # 1. Boundary Polygons
    boundary_features = []
    if is_statewide:
        for d_key, d_info in DISTRICT_BOUNDARIES.items():
            boundary_features.append({
                "type": "Feature",
                "id": f"BOUNDARY_{d_key.upper()}",
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [d_info["coords"]]
                },
                "properties": {
                    "district_key": d_key,
                    "name": d_info["name"],
                    "division": d_info["division"],
                    "area_sqkm": d_info["area_sqkm"],
                    "center": d_info["center"],
                    "area_type": "district"
                }
            })
    else:
        d_info = DISTRICT_BOUNDARIES.get(district_key) or DISTRICT_BOUNDARIES["bengaluru"]
        boundary_features.append({
            "type": "Feature",
            "id": f"BOUNDARY_{district_key.upper()}",
            "geometry": {
                "type": "Polygon",
                "coordinates": [d_info["coords"]]
            },
            "properties": {
                "district_key": district_key,
                "name": d_info["name"],
                "division": d_info["division"],
                "area_sqkm": d_info["area_sqkm"],
                "center": d_info["center"],
                "area_type": "district"
            }
        })

    layers["boundary"] = {
        "type": "FeatureCollection",
        "features": boundary_features
    }
    feature_counts["boundary"] = len(boundary_features)

    # 2. Risk Stations / Built-up Transformation Points
    if include_risk:
        risk_features = []
        for st in statewide_registry.get_stations(None if is_statewide else district_key):
            risk_features.append({
                "type": "Feature",
                "id": st["station_id"],
                "geometry": {
                    "type": "Point",
                    "coordinates": st["coordinates"]
                },
                "properties": {
                    "station_id": st["station_id"],
                    "station_name": st["station_name"],
                    "district_name": st["district_name"],
                    "zone": st["zone"],
                    "risk_score": st["risk_score"],
                    "risk_level": st["risk_level"],
                    "current_class": st["current_class"],
                    "predicted_class_3yr": st["predicted_class_3yr"],
                    "dominant_driver": st["dominant_driver"]
                }
            })
        layers["risk_stations"] = {
            "type": "FeatureCollection",
            "features": risk_features
        }
        feature_counts["risk_stations"] = len(risk_features)

    # 3. Spatial Hotspot Clusters (including dynamically auto-detected hotspots)
    if include_hotspots:
        hotspot_features = []
        for hs in statewide_registry.get_hotspots(None if is_statewide else district_key):
            hotspot_features.append({
                "type": "Feature",
                "id": hs["code"],
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [hs["coords"]]
                },
                "properties": {
                    "code": hs["code"],
                    "name": hs["name"],
                    "district_name": hs.get("district_name", "Karnataka"),
                    "level": hs.get("level", "HIGH"),
                    "hotspot_level": hs.get("level", "HIGH"),
                    "avg_risk_score": hs.get("avg_risk_score", 0.85),
                    "risk_score": hs.get("avg_risk_score", 0.85),
                    "area_hectares": hs.get("area_hectares", 1200.0),
                    "dominant_transition": hs.get("dominant_transition", "Cropland -> Built-up"),
                    "event_count": hs.get("event_count", 3),
                    "auto_detected": hs.get("auto_detected", False)
                }
            })
        layers["hotspots"] = {
            "type": "FeatureCollection",
            "features": hotspot_features
        }
        feature_counts["hotspots"] = len(hotspot_features)

    # 4. Verified Change Events (including dynamically auto-detected change events)
    if include_events:
        event_features = []
        for ev in statewide_registry.get_events(None if is_statewide else district_key):
            det_date = ev.get("first_detected_date", "")
            if det_date and int(det_date[:4]) > epoch_year:
                continue
            event_features.append({
                "type": "Feature",
                "id": ev["event_code"],
                "geometry": {
                    "type": "Point",
                    "coordinates": ev["coordinates"]
                },
                "properties": {
                    "event_code": ev["event_code"],
                    "district_name": ev.get("district_name", "Karnataka"),
                    "change_type": ev.get("change_type", "gradual"),
                    "previous_class": ev.get("previous_class", "Cropland"),
                    "current_class": ev.get("current_class", "Built-up"),
                    "persistence_level": ev.get("persistence_level", "persistent"),
                    "confidence": ev.get("confidence", 0.92),
                    "severity": ev.get("severity", 0.85),
                    "trajectory": ev.get("trajectory", []),
                    "first_detected_date": ev.get("first_detected_date"),
                    "auto_detected": ev.get("auto_detected", False)
                }
            })
        layers["events"] = {
            "type": "FeatureCollection",
            "features": event_features
        }
        feature_counts["events"] = len(event_features)

    # 5. Early Warning Alerts
    if include_alerts:
        alert_features = []
        for al in statewide_registry.get_alerts(None if is_statewide else district_key):
            alert_features.append({
                "type": "Feature",
                "id": al["trigger_id"],
                "geometry": {
                    "type": "Point",
                    "coordinates": al["coordinates"]
                },
                "properties": {
                    "trigger_id": al["trigger_id"],
                    "rule_id": al.get("rule_id", "RULE-AUTO"),
                    "rule_name": al.get("rule_name", "Automated Early Warning Trigger"),
                    "severity": al.get("severity", "HIGH"),
                    "escalation_tier": al.get("escalation_tier", "TIER_2_URGENT"),
                    "station_name": al.get("station_name", "Monitoring Station"),
                    "sms_status": al.get("sms_status", "SIMULATED"),
                    "recipient_name": al.get("recipient_name", "District Collectorate"),
                    "triggered_at": al.get("triggered_at", datetime.datetime.utcnow().isoformat() + "Z")
                }
            })
        layers["alerts"] = {
            "type": "FeatureCollection",
            "features": alert_features
        }
        feature_counts["alerts"] = len(alert_features)

    return {
        "epoch_year": epoch_year,
        "study_area": district_key,
        "layers": layers,
        "feature_counts": feature_counts,
        "generated_at": datetime.datetime.utcnow().isoformat() + "Z"
    }
