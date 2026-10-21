# Data Sources: LAND-XAI Multi-Mission Earth Observation Architecture

This document details the multi-mission satellite and geospatial datasets integrated into the **LAND-XAI** framework for Karnataka land transformation intelligence.

---

## 1. NASA Earth Science Data Integration

LAND-XAI provides operational integration with NASA Earth Science missions via STAC (SpatioTemporal Asset Catalog) protocols and NASA Earthdata access.

### 1.1 NASA Harmonized Landsat Sentinel-2 (HLS v2.0)
- **Missions**: NASA/USGS Landsat-8/9 OLI (`hls2-l30`) and ESA Sentinel-2 MSI (`hls2-s30`)
- **Harmonization Standard**: Atmospheric correction via LaSRC, BRDF normalization to nadir view angle, bandpass adjustment, and gridding to a common 30m UTM grid (MGRS tiling).
- **Spatial Resolution**: 30 meters
- **Temporal Frequency**: 2–3 day combined revisit (compared to 5 days for Sentinel-2 alone or 8–16 days for Landsat alone)
- **STAC Collections**:
  - `hls2-l30`: Landsat 8/9 OLI Surface Reflectance
  - `hls2-s30`: Sentinel-2A/B MSI Surface Reflectance
- **Key Spectral Bands**: Blue (B02), Green (B03), Red (B04), NIR Narrow (B8A/B05), SWIR-1 (B11/B06), SWIR-2 (B12/B07), Fmask (QA/Cloud mask)
- **Role in LAND-XAI**:
  - **Prithvi Foundation Model Pretraining**: Serves as the native pretraining backbone for NASA/IBM Prithvi-EO 100M temporal Vision Transformers.
  - **Cloud-Penetrating Multi-Mission Synthesis**: High revisit rate allows dense seasonal compositing during monsoon cycles over the Western Ghats and Deccan Plateau.

### 1.2 NASA/USGS Landsat Collection 2 Level-2 Surface Reflectance
- **Missions**: Landsat 4-5 TM (1984–2012), Landsat 7 ETM+ (1999–present), Landsat 8-9 OLI/TIRS (2013–present)
- **Spatial Resolution**: 30 meters (visible, NIR, SWIR); 100m resampled thermal
- **STAC Collection**: `landsat-c2-l2`
- **Role in LAND-XAI**:
  - **Multi-Decadal Transformation Memory**: While Sentinel-2 only provides data from 2015 onwards, NASA Landsat unlocks a continuous 40-year archival record (1984–present).
  - Enables long-horizon baseline comparisons of peri-urban expansion, lake loss (e.g., Bellandur, Varthur), and deforestation across Karnataka over four decades.

### 1.3 NASADEM (NASA SRTM Global 1 Arc-Second DEM)
- **Mission**: Shuttle Radar Topography Mission (SRTM) reprocessed with ICESat laser altimetry and ASTER GDEM
- **Spatial Resolution**: 30 meters (1 arc-second)
- **STAC Collection**: `nasadem`
- **Role in LAND-XAI**:
  - Provides elevation, slope, aspect, and topographic wetness indices used as static geophysical features in Module 11 (Future Transformation Risk Prediction).

### 1.4 MODIS Terra/Aqua Vegetation Indices (MOD13Q1 / MYD13Q1)
- **Spatial Resolution**: 250 meters
- **Temporal Frequency**: 16-day composites (2000–present)
- **STAC Collection**: `modis-13Q1-061`
- **Role in LAND-XAI**:
  - Regional macro-vegetation phenology monitoring, drought cycle correlation, and seasonal baseline normalization.

---

## 2. ESA Copernicus Sentinel-2 (Primary Operational Engine)
- **Provider**: European Space Agency (ESA) Copernicus Programme
- **Sensors**: MultiSpectral Instrument (MSI) on Sentinel-2A and Sentinel-2B
- **Spatial Resolution**: 10m (B2, B3, B4, B8), 20m (B5, B6, B7, B8A, B11, B12), 60m (B1, B9, B10)
- **Temporal Revisit**: 5 days at the equator, 3–4 days over mid-latitudes
- **STAC Collection**: `sentinel-2-l2a`
- **Access Endpoints**: Microsoft Planetary Computer STAC, Copernicus Data Space Ecosystem (CDSE)
- **Role in LAND-XAI**: Primary high-resolution multi-temporal engine driving 10m Land Use Land Cover (LULC) classification and change detection across 2022–2026.

---

## 3. Dynamic World (Near Real-Time LULC)
- **Provider**: Google / World Resources Institute (WRI)
- **Spatial Resolution**: 10 meters (aligned with Sentinel-2)
- **Classes**: 9 classes (water, trees, grass, flooded_vegetation, crops, shrub_and_scrub, built, bare, snow_and_ice)
- **Access Protocol**: Google Earth Engine (GEE) Python API (`GOOGLE/DYNAMICWORLD/V1`)
- **Role in LAND-XAI**: Continuous probabilistic land cover estimation and validation of seasonal shifts.

---

## 4. ESA WorldCover
- **Provider**: European Space Agency
- **Spatial Resolution**: 10 meters
- **Editions**: 2020 (v100), 2021 (v200)
- **Classes**: 11 global land cover categories
- **STAC Collection**: `esa-worldcover`
- **Role in LAND-XAI**: Static reference baseline for establishing multi-year conversion origins and anchor ground truth.

---

## 5. Administrative Jurisdictions (Karnataka Boundaries)
- **Source**: Survey of India / Karnataka Geographic Information System (KGIS) / OpenStreetMap
- **Coordinate Reference System (CRS)**: WGS 84 (EPSG:4326); reprojected to UTM Zone 43N (EPSG:32643) for area and metric distance computations
- **Coverage**: 31 Districts and 240 Taluks of Karnataka State, with high-resolution pilot basins for Bengaluru Urban.

---

## 6. Multi-Sensor Data Quality & Harmonization Protocols
1. **Cloud & Shadow Filtering**:
   - Sentinel-2: Scene Classification Layer (SCL) bitmask; cloud/shadow thresholds $\le 20\%$.
   - NASA HLS: Quality Assurance (QA / Fmask) bitmask identifying cloud, cloud shadow, adjacent cloud, and aerosol optical depth.
2. **Spatial Resampling & Grid Registration**:
   - High-resolution (10m) Sentinel-2 and moderate-resolution (30m) NASA HLS/Landsat are co-registered to standard UTM tiling grids via bilinear and nearest-neighbor resampling.
3. **Spectral Reflectance Standardization**:
   - All optical data are standardized to Bottom-Of-Atmosphere (BOA) Surface Reflectance scaled to $[0.0, 1.0]$.
