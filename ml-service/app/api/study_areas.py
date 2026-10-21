import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query

logger = logging.getLogger(__name__)
router = APIRouter()

# =============================================================================
# LAND-XAI: Statewide Karnataka Study Areas Registry
# Covers the Entire State of Karnataka: 1 State Framework + All 31 Districts
# Organized across 4 Administrative Divisions:
# 1. Bengaluru Division (9 Districts)
# 2. Mysuru Division (8 Districts)
# 3. Belagavi Division (7 Districts)
# 4. Kalaburagi Division (7 Districts)
# =============================================================================

KARNATAKA_STUDY_AREAS: List[Dict[str, Any]] = [
    # -------------------------------------------------------------------------
    # STATE LEVEL (1)
    # -------------------------------------------------------------------------
    {
        "id": 1,
        "name": "Karnataka",
        "code": "KA",
        "area_type": "state",
        "parent_id": None,
        "division": "Statewide",
        "centroid": [75.7139, 15.3173],
        "bbox": [74.05, 11.59, 78.59, 18.45],
        "area_sqkm": 191791.0,
        "districts_count": 31,
        "properties": {
            "capital": "Bengaluru",
            "divisions": ["Bengaluru", "Mysuru", "Belagavi", "Kalaburagi"],
            "climate_zones": ["Coastal", "Malnad", "North Dry", "Central", "South Transition"],
            "description": "Entire State of Karnataka (All 31 Districts)"
        }
    },

    # -------------------------------------------------------------------------
    # BENGALURU DIVISION (9 Districts)
    # -------------------------------------------------------------------------
    {
        "id": 2,
        "name": "Bengaluru Urban",
        "code": "KA-BLR",
        "area_type": "district",
        "parent_id": 1,
        "division": "Bengaluru",
        "centroid": [77.5946, 12.9716],
        "bbox": [77.46, 12.73, 77.78, 13.14],
        "area_sqkm": 2190.0,
        "taluks": ["Bengaluru North", "Bengaluru South", "Bengaluru East", "Anekal", "Yelahanka"],
        "properties": {
            "tier": "Tier-1 Metropolitan / Global Tech Hub",
            "primary_drivers": ["IT Corridor Expansion", "Peri-urban Sprawl", "Lake Buffer Encroachment"],
            "monitoring_status": "PILOT_INTENSIVE"
        }
    },
    {
        "id": 3,
        "name": "Bengaluru Rural",
        "code": "KA-BLR-R",
        "area_type": "district",
        "parent_id": 1,
        "division": "Bengaluru",
        "centroid": [77.5300, 13.2300],
        "bbox": [77.10, 13.00, 77.95, 13.55],
        "area_sqkm": 2295.0,
        "taluks": ["Devanahalli", "Doddaballapura", "Hosakote", "Nelamangala"],
        "properties": {
            "tier": "Aviation & Logistics Outskirts",
            "primary_drivers": ["Aerotropolis & Logistics Expansion", "Industrial Farmland Conversion"],
            "monitoring_status": "HIGH_VULNERABILITY"
        }
    },
    {
        "id": 4,
        "name": "Ramanagara",
        "code": "KA-RAM",
        "area_type": "district",
        "parent_id": 1,
        "division": "Bengaluru",
        "centroid": [77.2810, 12.7150],
        "bbox": [77.00, 12.40, 77.60, 13.00],
        "area_sqkm": 3556.0,
        "taluks": ["Ramanagara", "Channapatna", "Kanakapura", "Magadi"],
        "properties": {
            "tier": "Silk City & Expressway Satellite Corridor",
            "primary_drivers": ["Bengaluru-Mysuru Expressway Ribbon Sprawl", "Granite Quarrying"],
            "monitoring_status": "RAPID_TRANSITION"
        }
    },
    {
        "id": 5,
        "name": "Chikkaballapur",
        "code": "KA-CKB",
        "area_type": "district",
        "parent_id": 1,
        "division": "Bengaluru",
        "centroid": [77.7275, 13.4355],
        "bbox": [77.40, 13.20, 78.20, 13.95],
        "area_sqkm": 4244.0,
        "taluks": ["Chikkaballapur", "Bagepalli", "Chintamani", "Gauribidanur", "Gudibanda", "Sidlaghatta"],
        "properties": {
            "tier": "Semi-Arid Agro-Horticulture & University Belt",
            "primary_drivers": ["Industrial Estates", "Groundwater Stress Zone"],
            "monitoring_status": "REGIONAL_WATCH"
        }
    },
    {
        "id": 6,
        "name": "Kolar",
        "code": "KA-KLR",
        "area_type": "district",
        "parent_id": 1,
        "division": "Bengaluru",
        "centroid": [78.1291, 13.1367],
        "bbox": [77.80, 12.80, 78.60, 13.60],
        "area_sqkm": 3969.0,
        "taluks": ["Kolar", "Bangarapet", "Malur", "Mulbagal", "Srinivaspur", "KGF"],
        "properties": {
            "tier": "Golden Belt & Auto Industrial Node",
            "primary_drivers": ["Chennai-Bengaluru Industrial Corridor", "Industrial Park Growth"],
            "monitoring_status": "REGIONAL_WATCH"
        }
    },
    {
        "id": 7,
        "name": "Tumakuru",
        "code": "KA-TMK",
        "area_type": "district",
        "parent_id": 1,
        "division": "Bengaluru",
        "centroid": [77.1010, 13.3409],
        "bbox": [76.35, 12.75, 77.50, 14.35],
        "area_sqkm": 10597.0,
        "taluks": ["Tumakuru", "Chikkanayakanahalli", "Gubbi", "Koratagere", "Kunigal", "Madhugiri", "Pavagada", "Sira", "Tiptur", "Turuvekere"],
        "properties": {
            "tier": "Industrial Smart City & Mega Solar Nexus",
            "primary_drivers": ["CBIC Industrial Node (Vasanthanarasapura)", "Pavagada Solar Park"],
            "monitoring_status": "STRATEGIC_EXPANSION"
        }
    },
    {
        "id": 8,
        "name": "Chitradurga",
        "code": "KA-CTA",
        "area_type": "district",
        "parent_id": 1,
        "division": "Bengaluru",
        "centroid": [76.3980, 14.2251],
        "bbox": [75.80, 13.70, 77.00, 15.05],
        "area_sqkm": 8440.0,
        "taluks": ["Chitradurga", "Challakere", "Hiriyur", "Holalkere", "Hosadurga", "Molakalmuru"],
        "properties": {
            "tier": "Central Deccan Renewable Energy & Science City",
            "primary_drivers": ["Wind & Solar Farms", "Aeronautical Test Range Infrastructure"],
            "monitoring_status": "REGIONAL_WATCH"
        }
    },
    {
        "id": 9,
        "name": "Davanagere",
        "code": "KA-DVG",
        "area_type": "district",
        "parent_id": 1,
        "division": "Bengaluru",
        "centroid": [75.9218, 14.4644],
        "bbox": [75.50, 13.80, 76.40, 14.90],
        "area_sqkm": 4460.0,
        "taluks": ["Davanagere", "Harihara", "Channagiri", "Honnali", "Nyamathi", "Jagalur"],
        "properties": {
            "tier": "Textile & Agro-Processing Basin",
            "primary_drivers": ["Tungabhadra River Agriculture", "Food Processing Corridors"],
            "monitoring_status": "AGRO_MONITOR"
        }
    },
    {
        "id": 10,
        "name": "Shivamogga",
        "code": "KA-SHV",
        "area_type": "district",
        "parent_id": 1,
        "division": "Bengaluru",
        "centroid": [75.5681, 13.9299],
        "bbox": [74.65, 13.45, 76.10, 14.65],
        "area_sqkm": 8477.0,
        "taluks": ["Shivamogga", "Bhadravati", "Sagar", "Shikaripura", "Soraba", "Thirthahalli", "Hosanagara"],
        "properties": {
            "tier": "Gateway to Malnad / Western Ghats Biodiversity",
            "primary_drivers": ["Arecanut & Plantation Expansion", "Sharavathi Hydro Buffer"],
            "monitoring_status": "BIODIVERSITY_MONITOR"
        }
    },

    # -------------------------------------------------------------------------
    # MYSURU DIVISION (8 Districts)
    # -------------------------------------------------------------------------
    {
        "id": 11,
        "name": "Mysuru",
        "code": "KA-MYS",
        "area_type": "district",
        "parent_id": 1,
        "division": "Mysuru",
        "centroid": [76.6394, 12.2958],
        "bbox": [75.90, 11.75, 77.15, 12.60],
        "area_sqkm": 6854.0,
        "taluks": ["Mysuru", "Nanjangud", "Hunsur", "T. Narasipura", "K.R. Nagar", "Heggadadevankote", "Periyapatna", "Saragur"],
        "properties": {
            "tier": "Tier-2 Heritage & Tech Growth Corridor",
            "primary_drivers": ["KIADB Industrial Area Expansion", "Suburban Ribbon Sprawl"],
            "monitoring_status": "SECONDARY_EXPANSION"
        }
    },
    {
        "id": 12,
        "name": "Chamarajanagar",
        "code": "KA-CRN",
        "area_type": "district",
        "parent_id": 1,
        "division": "Mysuru",
        "centroid": [76.9437, 11.9261],
        "bbox": [76.40, 11.65, 77.75, 12.30],
        "area_sqkm": 5101.0,
        "taluks": ["Chamarajanagar", "Gundlupet", "Kollegal", "Yelandur", "Hanur"],
        "properties": {
            "tier": "Southern Forest & Tiger Reserve Sanctuary",
            "primary_drivers": ["Bandipur & BRT Wildlife Corridors", "Quarrying Buffer Encroachment"],
            "monitoring_status": "ECOLOGICAL_FRAGILITY_WATCH"
        }
    },
    {
        "id": 13,
        "name": "Mandya",
        "code": "KA-MND",
        "area_type": "district",
        "parent_id": 1,
        "division": "Mysuru",
        "centroid": [76.8951, 12.5218],
        "bbox": [76.30, 12.20, 77.30, 13.05],
        "area_sqkm": 4961.0,
        "taluks": ["Mandya", "Maddur", "Malavalli", "Pandavapura", "Srirangapatna", "Krishnarajpet", "Nagamangala"],
        "properties": {
            "tier": "Sugar City / Cauvery Canal Agricultural Heartland",
            "primary_drivers": ["Expressway Corridor Conversion", "Prime Paddy/Sugarcane Preservation"],
            "monitoring_status": "AGRO_MONITOR"
        }
    },
    {
        "id": 14,
        "name": "Hassan",
        "code": "KA-HSN",
        "area_type": "district",
        "parent_id": 1,
        "division": "Mysuru",
        "centroid": [76.1004, 13.0033],
        "bbox": [75.55, 12.50, 76.65, 13.55],
        "area_sqkm": 6814.0,
        "taluks": ["Hassan", "Alur", "Arkalgud", "Arsikere", "Belur", "Channarayapatna", "Holenarasipura", "Sakleshpur"],
        "properties": {
            "tier": "Malnad-Maidan Transition & Coffee Gateway",
            "primary_drivers": ["Western Ghats Slopes Clearing", "National Highway Linear Sprawl"],
            "monitoring_status": "REGIONAL_WATCH"
        }
    },
    {
        "id": 15,
        "name": "Kodagu (Coorg)",
        "code": "KA-KDG",
        "area_type": "district",
        "parent_id": 1,
        "division": "Mysuru",
        "centroid": [75.8069, 12.3375],
        "bbox": [75.35, 11.90, 76.15, 12.85],
        "area_sqkm": 4102.0,
        "taluks": ["Madikeri", "Somwarpet", "Virajpet", "Kushalnagar", "Ponnampet"],
        "properties": {
            "tier": "Cauvery Catchment / Fragile Hill Ecology",
            "primary_drivers": ["Resort & Tourism Sprawl", "Landslide Risk Monitoring", "Forest Canopy Cover"],
            "monitoring_status": "ECOLOGICAL_FRAGILITY_WATCH"
        }
    },
    {
        "id": 16,
        "name": "Chikkamagaluru",
        "code": "KA-CKM",
        "area_type": "district",
        "parent_id": 1,
        "division": "Mysuru",
        "centroid": [75.7754, 13.3153],
        "bbox": [75.05, 12.90, 76.35, 13.90],
        "area_sqkm": 7201.0,
        "taluks": ["Chikkamagaluru", "Kadur", "Koppa", "Mudigere", "N.R. Pura", "Sringeri", "Tarikere", "Ajjampura"],
        "properties": {
            "tier": "Coffee Capital & Bhadra River Catchment",
            "primary_drivers": ["Shola Forest & Kudremukh Eco Protection", "Plantation Land Encroachment"],
            "monitoring_status": "BIODIVERSITY_MONITOR"
        }
    },
    {
        "id": 17,
        "name": "Udupi",
        "code": "KA-UDP",
        "area_type": "district",
        "parent_id": 1,
        "division": "Mysuru",
        "centroid": [74.7421, 13.3409],
        "bbox": [74.55, 13.05, 75.20, 13.90],
        "area_sqkm": 3880.0,
        "taluks": ["Udupi", "Kundapura", "Karkala", "Byndoor", "Brahmavara", "Kaup", "Hebri"],
        "properties": {
            "tier": "Coastal Educational & Port Fringe",
            "primary_drivers": ["Coastal Regulation Zone (CRZ) Compliance", "Estuary & Mangrove Modification"],
            "monitoring_status": "COASTAL_CRZ_MONITOR"
        }
    },
    {
        "id": 18,
        "name": "Dakshina Kannada",
        "code": "KA-DKN",
        "area_type": "district",
        "parent_id": 1,
        "division": "Mysuru",
        "centroid": [75.0500, 12.8700],
        "bbox": [74.75, 12.45, 75.60, 13.25],
        "area_sqkm": 4866.0,
        "taluks": ["Mangaluru", "Bantwal", "Puttur", "Belthangady", "Sullia", "Moodbidri", "Kadaba"],
        "properties": {
            "tier": "Major All-Weather Deepwater Port & Coastal Economic Zone",
            "primary_drivers": ["Port & Petrochemical Expansion (MSEZ)", "Coastal Erosion & River Basin Dynamics"],
            "monitoring_status": "ECOLOGICAL_FRAGILITY_WATCH"
        }
    },

    # -------------------------------------------------------------------------
    # BELAGAVI DIVISION (7 Districts)
    # -------------------------------------------------------------------------
    {
        "id": 19,
        "name": "Belagavi",
        "code": "KA-BEL",
        "area_type": "district",
        "parent_id": 1,
        "division": "Belagavi",
        "centroid": [74.4977, 15.8497],
        "bbox": [74.08, 15.35, 75.40, 16.95],
        "area_sqkm": 13415.0,
        "taluks": ["Belagavi", "Gokak", "Chikkodi", "Athani", "Bailhongal", "Saundatti", "Khanapur", "Ramdurg", "Hukkeri", "Raybag", "Kagwad", "Mudalgi", "Nippani", "Kittur"],
        "properties": {
            "tier": "Second Capital & Industrial-Sugar Basin",
            "primary_drivers": ["Foundry & Aerospace Precision Corridor", "Irrigation-to-Urban Conversion"],
            "monitoring_status": "REGIONAL_WATCH"
        }
    },
    {
        "id": 20,
        "name": "Bagalkote",
        "code": "KA-BGK",
        "area_type": "district",
        "parent_id": 1,
        "division": "Belagavi",
        "centroid": [75.6615, 16.1691],
        "bbox": [75.05, 15.80, 76.35, 16.60],
        "area_sqkm": 6575.0,
        "taluks": ["Bagalkote", "Badami", "Bilagi", "Hungund", "Jamkhandi", "Mudhol", "Guledgudda", "Rabkavi Banhatti", "Ilkal"],
        "properties": {
            "tier": "Heritage Silk & Ghataprabha River Basin",
            "primary_drivers": ["Almatti Dam Backwater Dynamics", "Limestone Mining & Sugar Mills"],
            "monitoring_status": "REGIONAL_WATCH"
        }
    },
    {
        "id": 21,
        "name": "Vijayapura",
        "code": "KA-BJP",
        "area_type": "district",
        "parent_id": 1,
        "division": "Belagavi",
        "centroid": [75.7100, 16.8302],
        "bbox": [75.05, 16.15, 76.50, 17.50],
        "area_sqkm": 10494.0,
        "taluks": ["Vijayapura", "Indi", "Basavana Bagewadi", "Sindgi", "Muddebihal", "Talikoti", "Chadchan", "Tikota", "Babaleshwar", "Kolhar", "Devar Hippargi"],
        "properties": {
            "tier": "Deccan Historical Hub & Horticultural Basin",
            "primary_drivers": ["Krishna River Irrigation Expansion", "Dryland Horticulture Sprawl"],
            "monitoring_status": "AGRO_MONITOR"
        }
    },
    {
        "id": 22,
        "name": "Dharwad",
        "code": "KA-DHW",
        "area_type": "district",
        "parent_id": 1,
        "division": "Belagavi",
        "centroid": [75.0854, 15.3647],
        "bbox": [74.80, 15.05, 75.45, 15.70],
        "area_sqkm": 4260.0,
        "taluks": ["Hubballi Urban", "Hubballi Rural", "Dharwad", "Kalghatgi", "Kundgol", "Navalgund", "Alnavar", "Annigeri"],
        "properties": {
            "tier": "North Karnataka Commercial & Transit Nexus",
            "primary_drivers": ["Twin City Agglomeration Merge", "FMCG & Industrial Corridors"],
            "monitoring_status": "COMMERCIAL_HUB_MONITOR"
        }
    },
    {
        "id": 23,
        "name": "Gadag",
        "code": "KA-GDG",
        "area_type": "district",
        "parent_id": 1,
        "division": "Belagavi",
        "centroid": [75.6333, 15.4167],
        "bbox": [75.25, 14.90, 76.05, 15.90],
        "area_sqkm": 4656.0,
        "taluks": ["Gadag", "Betageri", "Ron", "Shirhatti", "Mundargi", "Nargund", "Gajendragad", "Lakshmeshwar"],
        "properties": {
            "tier": "Wind Energy & Kapotagudda Medicinal Forest Basin",
            "primary_drivers": ["Wind Power Farm Proliferation", "Kapotagudda Wildlife Conservation"],
            "monitoring_status": "REGIONAL_WATCH"
        }
    },
    {
        "id": 24,
        "name": "Haveri",
        "code": "KA-HVR",
        "area_type": "district",
        "parent_id": 1,
        "division": "Belagavi",
        "centroid": [75.3986, 14.7970],
        "bbox": [75.00, 14.30, 75.85, 15.10],
        "area_sqkm": 4823.0,
        "taluks": ["Haveri", "Byadagi", "Ranebennur", "Hangal", "Shiggaon", "Savanur", "Hirekerur", "Rattihalli"],
        "properties": {
            "tier": "Byadagi Spice Heartland & Blackbuck Sanctuary",
            "primary_drivers": ["Ranebennur Blackbuck Buffer Zone", "Agricultural Commercialization"],
            "monitoring_status": "AGRO_MONITOR"
        }
    },
    {
        "id": 25,
        "name": "Uttara Kannada",
        "code": "KA-UKN",
        "area_type": "district",
        "parent_id": 1,
        "division": "Belagavi",
        "centroid": [74.4500, 14.7950],
        "bbox": [74.10, 13.90, 75.10, 15.55],
        "area_sqkm": 10291.0,
        "taluks": ["Karwar", "Ankola", "Kumta", "Honnavar", "Bhatkal", "Sirsi", "Siddapur", "Yellapur", "Haliyal", "Joida", "Dandeli"],
        "properties": {
            "tier": "Dense Rainforest & Sea Bird Naval Base",
            "primary_drivers": ["Project Seabird Naval Base", "Kali Tiger Reserve & Rainforest Canopy Protection"],
            "monitoring_status": "BIODIVERSITY_MONITOR"
        }
    },

    # -------------------------------------------------------------------------
    # KALABURAGI DIVISION (7 Districts)
    # -------------------------------------------------------------------------
    {
        "id": 26,
        "name": "Kalaburagi",
        "code": "KA-KLB",
        "area_type": "district",
        "parent_id": 1,
        "division": "Kalaburagi",
        "centroid": [76.8343, 17.3297],
        "bbox": [76.05, 16.70, 77.65, 17.75],
        "area_sqkm": 10951.0,
        "taluks": ["Kalaburagi", "Afzalpur", "Aland", "Chincholi", "Chitapur", "Jevargi", "Sedam", "Kamalapur", "Yadrami", "Shahabad", "Kalagi"],
        "properties": {
            "tier": "Kalyana-Karnataka Drylands & Cement Belt",
            "primary_drivers": ["Limestone Mining & Heavy Cement Units", "Tur Dal Agricultural Basin"],
            "monitoring_status": "EXTRACTIVE_INDUSTRY_WATCH"
        }
    },
    {
        "id": 27,
        "name": "Bidar",
        "code": "KA-BDR",
        "area_type": "district",
        "parent_id": 1,
        "division": "Kalaburagi",
        "centroid": [77.5199, 17.9104],
        "bbox": [76.70, 17.55, 77.70, 18.45],
        "area_sqkm": 5448.0,
        "taluks": ["Bidar", "Basavakalyan", "Bhalki", "Homnabad", "Aurad", "Kamalnagar", "Chitguppa", "Hulsoor"],
        "properties": {
            "tier": "Crown of Karnataka / Laterite Plateau",
            "primary_drivers": ["Interstate Industrial Transit", "Karanja Catchment Modification"],
            "monitoring_status": "REGIONAL_WATCH"
        }
    },
    {
        "id": 28,
        "name": "Yadgir",
        "code": "KA-YDG",
        "area_type": "district",
        "parent_id": 1,
        "division": "Kalaburagi",
        "centroid": [77.1400, 16.7700],
        "bbox": [76.40, 16.20, 77.45, 17.00],
        "area_sqkm": 5270.0,
        "taluks": ["Yadgir", "Shahapur", "Shorapur", "Hunsagi", "Vadagera", "Gurmitkal"],
        "properties": {
            "tier": "Bhima-Krishna Doab Agro-Industrial Basin",
            "primary_drivers": ["Kadechur-Badiyal Bulk Drug Industrial Area", "Canal Irrigation Sprawl"],
            "monitoring_status": "REGIONAL_WATCH"
        }
    },
    {
        "id": 29,
        "name": "Raichur",
        "code": "KA-RCH",
        "area_type": "district",
        "parent_id": 1,
        "division": "Kalaburagi",
        "centroid": [77.3463, 16.2076],
        "bbox": [76.55, 15.80, 77.60, 16.60],
        "area_sqkm": 8427.0,
        "taluks": ["Raichur", "Manvi", "Sindhanur", "Devadurga", "Lingsugur", "Maski", "Sirwar"],
        "properties": {
            "tier": "Thermal Power & Paddy Bowl of Karnataka",
            "primary_drivers": ["RTPS Thermal Power Operations", "Tungabhadra Left Bank Canal Agriculture"],
            "monitoring_status": "AGRO_MONITOR"
        }
    },
    {
        "id": 30,
        "name": "Koppal",
        "code": "KA-KPL",
        "area_type": "district",
        "parent_id": 1,
        "division": "Kalaburagi",
        "centroid": [76.1554, 15.3456],
        "bbox": [75.75, 15.10, 76.60, 16.00],
        "area_sqkm": 5559.0,
        "taluks": ["Koppal", "Gangavathi", "Kushtagi", "Yelbarga", "Kanakagiri", "Karatagi", "Kuknoor"],
        "properties": {
            "tier": "Rice City & Anegundi Heritage Buffer",
            "primary_drivers": ["Koppal Toy Manufacturing Cluster", "Anjanadri Hills Ecological Preservation"],
            "monitoring_status": "REGIONAL_WATCH"
        }
    },
    {
        "id": 31,
        "name": "Ballari",
        "code": "KA-BLI",
        "area_type": "district",
        "parent_id": 1,
        "division": "Kalaburagi",
        "centroid": [76.9214, 15.1394],
        "bbox": [76.50, 14.80, 77.25, 15.75],
        "area_sqkm": 4252.0,
        "taluks": ["Ballari", "Siruguppa", "Sandur", "Kampli", "Kurugodu"],
        "properties": {
            "tier": "Steel & Iron Ore Mining Heartland",
            "primary_drivers": ["Sandur Open-Cast Iron Ore Mining", "Jindal Steel Complex Expansion"],
            "monitoring_status": "EXTRACTIVE_INDUSTRY_WATCH"
        }
    },
    {
        "id": 32,
        "name": "Vijayanagara",
        "code": "KA-VJN",
        "area_type": "district",
        "parent_id": 1,
        "division": "Kalaburagi",
        "centroid": [76.3909, 15.2689],
        "bbox": [75.80, 14.50, 76.60, 15.50],
        "area_sqkm": 5644.0,
        "taluks": ["Hosapete", "Harapanahalli", "Hagaribommanahalli", "Kotturu", "Hadagali", "Kudligi"],
        "properties": {
            "tier": "Hampi UNESCO World Heritage & TB Dam Catchment",
            "primary_drivers": ["UNESCO Hampi Buffer Zone Strict Protection", "Tungabhadra Reservoir Water Spread"],
            "monitoring_status": "HERITAGE_ECOLOGY_WATCH"
        }
    }
]


@router.get("")
@router.get("/")
def get_study_areas(
    area_type: Optional[str] = Query(None, description="Filter by area_type: state, district, taluk"),
    division: Optional[str] = Query(None, description="Filter by division: Bengaluru, Mysuru, Belagavi, Kalaburagi")
):
    """Retrieves all registered study areas across Karnataka (All 31 Districts + State)."""
    results = KARNATAKA_STUDY_AREAS
    if area_type:
        results = [sa for sa in results if sa["area_type"] == area_type.lower()]
    if division:
        results = [sa for sa in results if sa.get("division", "").lower() == division.lower()]
    return results


@router.get("/by-division")
def get_study_areas_grouped_by_division():
    """Returns districts organized by Karnataka's 4 administrative divisions."""
    grouped: Dict[str, List[Dict[str, Any]]] = {
        "Statewide": [],
        "Bengaluru": [],
        "Mysuru": [],
        "Belagavi": [],
        "Kalaburagi": []
    }
    for sa in KARNATAKA_STUDY_AREAS:
        div = sa.get("division", "Statewide")
        if div in grouped:
            grouped[div].append(sa)
    return grouped


@router.get("/geojson")
def get_study_areas_geojson():
    """Returns study area bounding polygons in GeoJSON FeatureCollection format."""
    features = []
    for sa in KARNATAKA_STUDY_AREAS:
        minx, miny, maxx, maxy = sa["bbox"]
        coordinates = [[
            [minx, miny],
            [maxx, miny],
            [maxx, maxy],
            [minx, maxy],
            [minx, miny]
        ]]
        features.append({
            "type": "Feature",
            "id": sa["id"],
            "geometry": {
                "type": "Polygon",
                "coordinates": coordinates
            },
            "properties": {
                "id": sa["id"],
                "name": sa["name"],
                "code": sa["code"],
                "area_type": sa["area_type"],
                "division": sa.get("division"),
                "centroid": sa["centroid"],
                "area_sqkm": sa["area_sqkm"],
                "monitoring_status": sa["properties"].get("monitoring_status")
            }
        })
    return {
        "type": "FeatureCollection",
        "features": features
    }


@router.get("/{area_id}")
def get_study_area_by_id(area_id: int):
    """Retrieves specific study area by numeric identifier."""
    area = next((sa for sa in KARNATAKA_STUDY_AREAS if sa["id"] == area_id), None)
    if not area:
        raise HTTPException(status_code=404, detail=f"Study area ID {area_id} not found")
    return area


@router.get("/name/{area_name}")
def get_study_area_by_name(area_name: str):
    """Retrieves specific study area by district or area name."""
    clean_query = area_name.lower().strip()
    area = next((sa for sa in KARNATAKA_STUDY_AREAS if sa["name"].lower() == clean_query or sa["code"].lower() == clean_query), None)
    if not area:
        # Partial match
        area = next((sa for sa in KARNATAKA_STUDY_AREAS if clean_query in sa["name"].lower()), None)
    if not area:
        raise HTTPException(status_code=404, detail=f"Study area '{area_name}' not found")
    return area


@router.get("/type/{area_type}")
def get_study_areas_by_type(area_type: str):
    """Retrieves study areas by administrative category (state, district, taluk)."""
    matches = [sa for sa in KARNATAKA_STUDY_AREAS if sa["area_type"].lower() == area_type.lower()]
    return matches
