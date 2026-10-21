-- =============================================================================
-- LAND-XAI: Statewide Karnataka District Geometries & Boundaries Seed
-- Covers ALL 31 Districts of Karnataka across 4 Administrative Divisions
-- =============================================================================

-- Bengaluru Division (9)
INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Bengaluru Rural',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((77.10 13.00, 77.95 13.00, 77.95 13.55, 77.10 13.55, 77.10 13.00))', 4326)),
    '{"code": "KA-BLR-R", "division": "Bengaluru", "area_sqkm": 2295.0, "tier": "Aviation & Logistics Outskirts", "monitoring_status": "HIGH_VULNERABILITY"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Ramanagara',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((77.00 12.40, 77.60 12.40, 77.60 13.00, 77.00 13.00, 77.00 12.40))', 4326)),
    '{"code": "KA-RAM", "division": "Bengaluru", "area_sqkm": 3556.0, "tier": "Silk City & Expressway Satellite Corridor", "monitoring_status": "RAPID_TRANSITION"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Chikkaballapur',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((77.40 13.20, 78.20 13.20, 78.20 13.95, 77.40 13.95, 77.40 13.20))', 4326)),
    '{"code": "KA-CKB", "division": "Bengaluru", "area_sqkm": 4244.0, "tier": "Semi-Arid Agro-Horticulture & University Belt", "monitoring_status": "REGIONAL_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Kolar',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((77.80 12.80, 78.60 12.80, 78.60 13.60, 77.80 13.60, 77.80 12.80))', 4326)),
    '{"code": "KA-KLR", "division": "Bengaluru", "area_sqkm": 3969.0, "tier": "Golden Belt & Auto Industrial Node", "monitoring_status": "REGIONAL_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Tumakuru',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((76.35 12.75, 77.50 12.75, 77.50 14.35, 76.35 14.35, 76.35 12.75))', 4326)),
    '{"code": "KA-TMK", "division": "Bengaluru", "area_sqkm": 10597.0, "tier": "Industrial Smart City & Mega Solar Nexus", "monitoring_status": "STRATEGIC_EXPANSION"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Chitradurga',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.80 13.70, 77.00 13.70, 77.00 15.05, 75.80 15.05, 75.80 13.70))', 4326)),
    '{"code": "KA-CTA", "division": "Bengaluru", "area_sqkm": 8440.0, "tier": "Central Deccan Renewable Energy & Science City", "monitoring_status": "REGIONAL_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Davanagere',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.50 13.80, 76.40 13.80, 76.40 14.90, 75.50 14.90, 75.50 13.80))', 4326)),
    '{"code": "KA-DVG", "division": "Bengaluru", "area_sqkm": 4460.0, "tier": "Textile & Agro-Processing Basin", "monitoring_status": "AGRO_MONITOR"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Shivamogga',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((74.65 13.45, 76.10 13.45, 76.10 14.65, 74.65 14.65, 74.65 13.45))', 4326)),
    '{"code": "KA-SHV", "division": "Bengaluru", "area_sqkm": 8477.0, "tier": "Gateway to Malnad / Western Ghats Biodiversity", "monitoring_status": "BIODIVERSITY_MONITOR"}'
) ON CONFLICT DO NOTHING;

-- Mysuru Division (8)
INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Mysuru',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.90 11.75, 77.15 11.75, 77.15 12.60, 75.90 12.60, 75.90 11.75))', 4326)),
    '{"code": "KA-MYS", "division": "Mysuru", "area_sqkm": 6854.0, "tier": "Tier-2 Heritage & Tech Growth Corridor", "monitoring_status": "SECONDARY_EXPANSION"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Chamarajanagar',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((76.40 11.65, 77.75 11.65, 77.75 12.30, 76.40 12.30, 76.40 11.65))', 4326)),
    '{"code": "KA-CRN", "division": "Mysuru", "area_sqkm": 5101.0, "tier": "Southern Forest & Tiger Reserve Sanctuary", "monitoring_status": "ECOLOGICAL_FRAGILITY_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Mandya',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((76.30 12.20, 77.30 12.20, 77.30 13.05, 76.30 13.05, 76.30 12.20))', 4326)),
    '{"code": "KA-MND", "division": "Mysuru", "area_sqkm": 4961.0, "tier": "Sugar City / Cauvery Canal Agricultural Heartland", "monitoring_status": "AGRO_MONITOR"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Hassan',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.55 12.50, 76.65 12.50, 76.65 13.55, 75.55 13.55, 75.55 12.50))', 4326)),
    '{"code": "KA-HSN", "division": "Mysuru", "area_sqkm": 6814.0, "tier": "Malnad-Maidan Transition & Coffee Gateway", "monitoring_status": "REGIONAL_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Kodagu',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.35 11.90, 76.15 11.90, 76.15 12.85, 75.35 12.85, 75.35 11.90))', 4326)),
    '{"code": "KA-KDG", "division": "Mysuru", "area_sqkm": 4102.0, "tier": "Cauvery Catchment / Fragile Hill Ecology", "monitoring_status": "ECOLOGICAL_FRAGILITY_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Chikkamagaluru',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.05 12.90, 76.35 12.90, 76.35 13.90, 75.05 13.90, 75.05 12.90))', 4326)),
    '{"code": "KA-CKM", "division": "Mysuru", "area_sqkm": 7201.0, "tier": "Coffee Capital & Bhadra River Catchment", "monitoring_status": "BIODIVERSITY_MONITOR"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Udupi',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((74.55 13.05, 75.20 13.05, 75.20 13.90, 74.55 13.90, 74.55 13.05))', 4326)),
    '{"code": "KA-UDP", "division": "Mysuru", "area_sqkm": 3880.0, "tier": "Coastal Educational & Port Fringe", "monitoring_status": "COASTAL_CRZ_MONITOR"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Dakshina Kannada',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((74.75 12.45, 75.60 12.45, 75.60 13.25, 74.75 13.25, 74.75 12.45))', 4326)),
    '{"code": "KA-DKN", "division": "Mysuru", "area_sqkm": 4866.0, "tier": "Major All-Weather Deepwater Port & Coastal Economic Zone", "monitoring_status": "ECOLOGICAL_FRAGILITY_WATCH"}'
) ON CONFLICT DO NOTHING;

-- Belagavi Division (7)
INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Belagavi',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((74.08 15.35, 75.40 15.35, 75.40 16.95, 74.08 16.95, 74.08 15.35))', 4326)),
    '{"code": "KA-BEL", "division": "Belagavi", "area_sqkm": 13415.0, "tier": "Second Capital & Industrial-Sugar Basin", "monitoring_status": "REGIONAL_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Bagalkote',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.05 15.80, 76.35 15.80, 76.35 16.60, 75.05 16.60, 75.05 15.80))', 4326)),
    '{"code": "KA-BGK", "division": "Belagavi", "area_sqkm": 6575.0, "tier": "Heritage Silk & Ghataprabha River Basin", "monitoring_status": "REGIONAL_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Vijayapura',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.05 16.15, 76.50 16.15, 76.50 17.50, 75.05 17.50, 75.05 16.15))', 4326)),
    '{"code": "KA-BJP", "division": "Belagavi", "area_sqkm": 10494.0, "tier": "Deccan Historical Hub & Horticultural Basin", "monitoring_status": "AGRO_MONITOR"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Dharwad',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((74.80 15.05, 75.45 15.05, 75.45 15.70, 74.80 15.70, 74.80 15.05))', 4326)),
    '{"code": "KA-DHW", "division": "Belagavi", "area_sqkm": 4260.0, "tier": "North Karnataka Commercial & Transit Nexus", "monitoring_status": "COMMERCIAL_HUB_MONITOR"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Gadag',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.25 14.90, 76.05 14.90, 76.05 15.90, 75.25 15.90, 75.25 14.90))', 4326)),
    '{"code": "KA-GDG", "division": "Belagavi", "area_sqkm": 4656.0, "tier": "Wind Energy & Kapotagudda Medicinal Forest Basin", "monitoring_status": "REGIONAL_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Haveri',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.00 14.30, 75.85 14.30, 75.85 15.10, 75.00 15.10, 75.00 14.30))', 4326)),
    '{"code": "KA-HVR", "division": "Belagavi", "area_sqkm": 4823.0, "tier": "Byadagi Spice Heartland & Blackbuck Sanctuary", "monitoring_status": "AGRO_MONITOR"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Uttara Kannada',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((74.10 13.90, 75.10 13.90, 75.10 15.55, 74.10 15.55, 74.10 13.90))', 4326)),
    '{"code": "KA-UKN", "division": "Belagavi", "area_sqkm": 10291.0, "tier": "Dense Rainforest & Sea Bird Naval Base", "monitoring_status": "BIODIVERSITY_MONITOR"}'
) ON CONFLICT DO NOTHING;

-- Kalaburagi Division (7)
INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Kalaburagi',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((76.05 16.70, 77.65 16.70, 77.65 17.75, 76.05 17.75, 76.05 16.70))', 4326)),
    '{"code": "KA-KLB", "division": "Kalaburagi", "area_sqkm": 10951.0, "tier": "Kalyana-Karnataka Drylands & Cement Belt", "monitoring_status": "EXTRACTIVE_INDUSTRY_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Bidar',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((76.70 17.55, 77.70 17.55, 77.70 18.45, 76.70 18.45, 76.70 17.55))', 4326)),
    '{"code": "KA-BDR", "division": "Kalaburagi", "area_sqkm": 5448.0, "tier": "Crown of Karnataka / Laterite Plateau", "monitoring_status": "REGIONAL_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Yadgir',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((76.40 16.20, 77.45 16.20, 77.45 17.00, 76.40 17.00, 76.40 16.20))', 4326)),
    '{"code": "KA-YDG", "division": "Kalaburagi", "area_sqkm": 5270.0, "tier": "Bhima-Krishna Doab Agro-Industrial Basin", "monitoring_status": "REGIONAL_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Raichur',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((76.55 15.80, 77.60 15.80, 77.60 16.60, 76.55 16.60, 76.55 15.80))', 4326)),
    '{"code": "KA-RCH", "division": "Kalaburagi", "area_sqkm": 8427.0, "tier": "Thermal Power & Paddy Bowl of Karnataka", "monitoring_status": "AGRO_MONITOR"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Koppal',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.75 15.10, 76.60 15.10, 76.60 16.00, 75.75 16.00, 75.75 15.10))', 4326)),
    '{"code": "KA-KPL", "division": "Kalaburagi", "area_sqkm": 5559.0, "tier": "Rice City & Anegundi Heritage Buffer", "monitoring_status": "REGIONAL_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Ballari',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((76.50 14.80, 77.25 14.80, 77.25 15.75, 76.50 15.75, 76.50 14.80))', 4326)),
    '{"code": "KA-BLI", "division": "Kalaburagi", "area_sqkm": 4252.0, "tier": "Steel & Iron Ore Mining Heartland", "monitoring_status": "EXTRACTIVE_INDUSTRY_WATCH"}'
) ON CONFLICT DO NOTHING;

INSERT INTO study_areas (name, area_type, parent_id, geometry, properties)
VALUES (
    'Vijayanagara',
    'district',
    1,
    ST_Multi(ST_GeomFromText('POLYGON((75.80 14.50, 76.60 14.50, 76.60 15.50, 75.80 15.50, 75.80 14.50))', 4326)),
    '{"code": "KA-VJN", "division": "Kalaburagi", "area_sqkm": 5644.0, "tier": "Hampi UNESCO World Heritage & TB Dam Catchment", "monitoring_status": "HERITAGE_ECOLOGY_WATCH"}'
) ON CONFLICT DO NOTHING;
