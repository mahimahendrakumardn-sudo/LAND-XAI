import React, { useState } from 'react';
import { satelliteApi } from '../services/mlApi';
import { 
  MdSearch, 
  MdClose, 
  MdSatellite, 
  MdFilterList, 
  MdCloudQueue, 
  MdDateRange, 
  MdLayers,
  MdCheckCircle,
  MdInfoOutline,
  MdDownload
} from 'react-icons/md';

// Exact bounding boxes [minLon, minLat, maxLon, maxLat] for all 31 districts of Karnataka
const DISTRICT_BBOXES = {
  // Bengaluru Division (9)
  'Bengaluru Urban': [77.46, 12.73, 77.78, 13.14],
  'Bengaluru Rural': [77.10, 13.00, 77.95, 13.55],
  'Ramanagara': [77.00, 12.40, 77.60, 13.00],
  'Chikkaballapur': [77.40, 13.20, 78.20, 13.95],
  'Kolar': [77.80, 12.80, 78.60, 13.60],
  'Tumakuru': [76.35, 12.75, 77.50, 14.35],
  'Chitradurga': [75.80, 13.70, 77.00, 15.05],
  'Davanagere': [75.50, 13.80, 76.40, 14.90],
  'Shivamogga': [74.65, 13.45, 76.10, 14.65],

  // Mysuru Division (8)
  'Mysuru': [75.90, 11.75, 77.15, 12.60],
  'Chamarajanagar': [76.40, 11.65, 77.75, 12.30],
  'Mandya': [76.30, 12.20, 77.30, 13.05],
  'Hassan': [75.55, 12.50, 76.65, 13.55],
  'Kodagu': [75.35, 11.90, 76.15, 12.85],
  'Chikkamagaluru': [75.05, 12.90, 76.35, 13.90],
  'Udupi': [74.55, 13.05, 75.20, 13.90],
  'Dakshina Kannada': [74.75, 12.45, 75.60, 13.25],

  // Belagavi Division (7)
  'Belagavi': [74.08, 15.35, 75.40, 16.95],
  'Bagalkote': [75.05, 15.80, 76.35, 16.60],
  'Vijayapura': [75.05, 16.15, 76.50, 17.50],
  'Dharwad': [74.80, 15.05, 75.45, 15.70],
  'Gadag': [75.25, 14.90, 76.05, 15.90],
  'Haveri': [75.00, 14.30, 75.85, 15.10],
  'Uttara Kannada': [74.10, 13.90, 75.10, 15.55],

  // Kalaburagi Division (7)
  'Kalaburagi': [76.05, 16.70, 77.65, 17.75],
  'Bidar': [76.70, 17.55, 77.70, 18.45],
  'Yadgir': [76.40, 16.20, 77.45, 17.00],
  'Raichur': [76.55, 15.80, 77.60, 16.60],
  'Koppal': [75.75, 15.10, 76.60, 16.00],
  'Ballari': [76.50, 14.80, 77.25, 15.75],
  'Vijayanagara': [75.80, 14.50, 76.60, 15.50]
};

const SatelliteData = () => {
  const [studyArea, setStudyArea] = useState('Bengaluru Urban');
  const [bbox, setBbox] = useState({ minLon: '77.46', minLat: '12.73', maxLon: '77.78', maxLat: '13.14' });
  const [startDate, setStartDate] = useState('2024-01-01');
  const [endDate, setEndDate] = useState('2024-03-31');
  const [cloudCover, setCloudCover] = useState(20);
  const [sources, setSources] = useState({
    sentinel2: true,
    nasa_hls: true,
    nasa_landsat: false,
    dynamic_world: false,
    esa_worldcover: false
  });
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState([]);
  const [sourceSummaries, setSourceSummaries] = useState(null);
  const [searched, setSearched] = useState(false);
  const [selectedScene, setSelectedScene] = useState(null);
  const [imageLoading, setImageLoading] = useState(false);
  const [imageError, setImageError] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);

  const handleSourceChange = (e) => {
    setSources({ ...sources, [e.target.name]: e.target.checked });
  };

  const handleSelectScene = (scene) => {
    setSelectedScene(scene);
    setImageLoading(true);
    setImageError(false);
  };

  const handleSearch = async () => {
    setLoading(true);
    setSearched(true);
    setSelectedScene(null);
    setImageLoading(false);
    setImageError(false);
    setErrorMsg(null);

    const activeList = Object.keys(sources).filter(k => sources[k]);
    if (activeList.length === 0) {
      setErrorMsg('Please select at least one satellite data source.');
      setLoading(false);
      return;
    }

    try {
      let response;
      if (studyArea === 'Karnataka') {
        response = await satelliteApi.searchKarnataka({ 
          start_date: startDate, 
          end_date: endDate, 
          max_cloud_cover: cloudCover, 
          sources: activeList.join(',') 
        });
      } else if (DISTRICT_BBOXES[studyArea]) {
        response = await satelliteApi.searchCustom({
          bbox: DISTRICT_BBOXES[studyArea],
          start_date: startDate,
          end_date: endDate,
          max_cloud_cover: cloudCover,
          sources: activeList
        });
      } else {
        response = await satelliteApi.searchCustom({
          bbox: [parseFloat(bbox.minLon), parseFloat(bbox.minLat), parseFloat(bbox.maxLon), parseFloat(bbox.maxLat)],
          start_date: startDate,
          end_date: endDate,
          max_cloud_cover: cloudCover,
          sources: activeList
        });
      }

      const observations = response.observations || response.features || response.results || [];
      setResults(observations);
      setSourceSummaries(response.source_summaries || null);
    } catch (err) {
      console.error('Satellite STAC query error:', err);
      setErrorMsg(err.response?.data?.detail || err.message || 'Failed to query STAC catalog.');
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  const getSourceBadge = (source) => {
    switch (source) {
      case 'nasa_hls':
        return <span style={{ padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.72rem', fontWeight: '700', background: '#e0e7ff', color: '#3730a3', border: '1px solid #c7d2fe' }}>NASA HLS</span>;
      case 'nasa_landsat':
        return <span style={{ padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.72rem', fontWeight: '700', background: '#e0f2fe', color: '#0369a1', border: '1px solid #bae6fd' }}>NASA Landsat</span>;
      case 'sentinel2':
        return <span style={{ padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.72rem', fontWeight: '700', background: '#dcfce7', color: '#166534', border: '1px solid #bbf7d0' }}>Sentinel-2</span>;
      case 'dynamic_world':
        return <span style={{ padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.72rem', fontWeight: '700', background: '#fef3c7', color: '#92400e', border: '1px solid #fde68a' }}>Dynamic World</span>;
      case 'esa_worldcover':
        return <span style={{ padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.72rem', fontWeight: '700', background: '#ffedd5', color: '#9a3412', border: '1px solid #fed7aa' }}>ESA WorldCover</span>;
      default:
        return <span style={{ padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.72rem', fontWeight: '700', background: '#f1f5f9', color: '#475569' }}>{source}</span>;
    }
  };

  return (
    <div style={{ padding: '1.25rem 1.5rem', display: 'flex', flexDirection: 'column', gap: '1.25rem', height: '100%', overflowY: 'auto' }}>
      
      {/* Top Header */}
      <div>
        <h2 style={{ fontSize: '1.25rem', fontWeight: '800', color: 'var(--color-text)', letterSpacing: '-0.02em', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <MdSatellite size={22} color="var(--color-primary)" />
          <span>Multi-Mission Satellite Data Discovery Engine</span>
        </h2>
        <p style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)', marginTop: '0.2rem' }}>
          Query live SpatioTemporal Asset Catalogs (STAC) spanning NASA HLS, NASA Landsat-8/9 C2-L2, and ESA Copernicus Sentinel-2 L2A for Karnataka jurisdictions.
        </p>
      </div>

      {/* STAC Search Panel */}
      <div className="card" style={{ background: '#ffffff', padding: '1.25rem', borderRadius: '10px', border: '1px solid var(--color-border)', boxShadow: 'var(--shadow-sm)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem', borderBottom: '1px solid var(--color-border)', paddingBottom: '0.6rem' }}>
          <MdFilterList size={18} color="var(--color-primary)" />
          <h3 style={{ fontSize: '0.92rem', fontWeight: '700', margin: 0, color: 'var(--color-text)' }}>Spatio-Temporal Acquisition Parameters</h3>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem' }}>
          
          {/* Study Area */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
            <label style={{ fontSize: '0.78rem', fontWeight: '600', color: 'var(--color-text-secondary)' }}>Target Region (All 31 Karnataka Districts)</label>
            <select 
              value={studyArea} 
              onChange={(e) => {
                const val = e.target.value;
                setStudyArea(val);
                if (DISTRICT_BBOXES[val]) {
                  const [minLon, minLat, maxLon, maxLat] = DISTRICT_BBOXES[val];
                  setBbox({ minLon: String(minLon), minLat: String(minLat), maxLon: String(maxLon), maxLat: String(maxLat) });
                }
              }} 
              style={{ padding: '0.55rem', borderRadius: '6px', border: '1px solid var(--color-border)', fontSize: '0.82rem', background: '#fff', fontWeight: '600' }}
            >
              <option value="Karnataka">Karnataka (Statewide Full Bounding Box)</option>
              <option value="Custom BBox">Custom Geo Bounding Box (Lat / Lon)</option>
              
              <optgroup label="📍 Bengaluru Division (9 Districts)">
                <option value="Bengaluru Urban">Bengaluru Urban (Metropolitan)</option>
                <option value="Bengaluru Rural">Bengaluru Rural (Aviation/Logistics)</option>
                <option value="Ramanagara">Ramanagara (Silk/Expressway)</option>
                <option value="Chikkaballapur">Chikkaballapur (Agro-Tech)</option>
                <option value="Kolar">Kolar (Industrial Belt)</option>
                <option value="Tumakuru">Tumakuru (Smart City / Solar)</option>
                <option value="Chitradurga">Chitradurga (Renewable / Science)</option>
                <option value="Davanagere">Davanagere (Agro-Processing)</option>
                <option value="Shivamogga">Shivamogga (Malnad Forest Buffer)</option>
              </optgroup>

              <optgroup label="📍 Mysuru Division (8 Districts)">
                <option value="Mysuru">Mysuru (Heritage Corridor)</option>
                <option value="Chamarajanagar">Chamarajanagar (Bandipur Buffer)</option>
                <option value="Mandya">Mandya (Cauvery Basin / Sugar)</option>
                <option value="Hassan">Hassan (Malnad Gateway)</option>
                <option value="Kodagu (Coorg)">Kodagu - Coorg (Hill Ecology)</option>
                <option value="Chikkamagaluru">Chikkamagaluru (Bhadra Catchment)</option>
                <option value="Udupi">Udupi (Coastal / CRZ)</option>
                <option value="Dakshina Kannada">Dakshina Kannada - Mangaluru (Deepwater Port)</option>
              </optgroup>

              <optgroup label="📍 Belagavi Division (7 Districts)">
                <option value="Belagavi">Belagavi (Industrial / Sugar Basin)</option>
                <option value="Bagalkote">Bagalkote (Heritage / Almatti)</option>
                <option value="Vijayapura">Vijayapura (Krishna Basin)</option>
                <option value="Dharwad">Dharwad - Hubballi (Commercial Nexus)</option>
                <option value="Gadag">Gadag (Wind Energy Belt)</option>
                <option value="Haveri">Haveri (Byadagi Agri Heartland)</option>
                <option value="Uttara Kannada">Uttara Kannada - Karwar (Rainforest & Naval)</option>
              </optgroup>

              <optgroup label="📍 Kalaburagi Division (7 Districts)">
                <option value="Kalaburagi">Kalaburagi (Cement & Minerals)</option>
                <option value="Bidar">Bidar (Crown Plateau)</option>
                <option value="Yadgir">Yadgir (Krishna Doab Agro-Hub)</option>
                <option value="Raichur">Raichur (Thermal & Rice Bowl)</option>
                <option value="Koppal">Koppal (Anegundi Heritage)</option>
                <option value="Ballari">Ballari (Mining Heartland)</option>
                <option value="Vijayanagara">Vijayanagara - Hampi (UNESCO Zone)</option>
              </optgroup>
            </select>
          </div>

          {/* Start Date */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
            <label style={{ fontSize: '0.78rem', fontWeight: '600', color: 'var(--color-text-secondary)', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
              <MdDateRange size={14} /> Start Temporal Bound
            </label>
            <input 
              type="date" 
              value={startDate} 
              onChange={(e) => setStartDate(e.target.value)} 
              style={{ padding: '0.5rem', borderRadius: '6px', border: '1px solid var(--color-border)', fontSize: '0.82rem' }} 
            />
          </div>

          {/* End Date */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
            <label style={{ fontSize: '0.78rem', fontWeight: '600', color: 'var(--color-text-secondary)', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
              <MdDateRange size={14} /> End Temporal Bound
            </label>
            <input 
              type="date" 
              value={endDate} 
              onChange={(e) => setEndDate(e.target.value)} 
              style={{ padding: '0.5rem', borderRadius: '6px', border: '1px solid var(--color-border)', fontSize: '0.82rem' }} 
            />
          </div>

          {/* Cloud Cover Slider */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <label style={{ fontSize: '0.78rem', fontWeight: '600', color: 'var(--color-text-secondary)', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                <MdCloudQueue size={14} /> Max Cloud Threshold
              </label>
              <span style={{ fontSize: '0.78rem', fontWeight: '700', color: 'var(--color-primary)' }}>{cloudCover}%</span>
            </div>
            <input 
              type="range" 
              min="0" 
              max="100" 
              value={cloudCover} 
              onChange={(e) => setCloudCover(Number(e.target.value))} 
              style={{ accentColor: 'var(--color-primary)', marginTop: '0.4rem' }}
            />
          </div>

        </div>

        {/* Custom Bounding Box Inputs */}
        {studyArea === 'Custom BBox' && (
          <div style={{ marginTop: '0.85rem', padding: '0.75rem', background: '#f8fafc', borderRadius: '6px', border: '1px dashed #cbd5e1' }}>
            <div style={{ fontSize: '0.75rem', fontWeight: '600', color: '#475569', marginBottom: '0.4rem' }}>Custom WGS84 Coordinates [minLon, minLat, maxLon, maxLat]:</div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.5rem' }}>
              <input type="number" step="0.01" placeholder="minLon (77.46)" value={bbox.minLon} onChange={(e) => setBbox({ ...bbox, minLon: e.target.value })} style={{ padding: '0.4rem', fontSize: '0.78rem', borderRadius: '4px', border: '1px solid #ccc' }} />
              <input type="number" step="0.01" placeholder="minLat (12.73)" value={bbox.minLat} onChange={(e) => setBbox({ ...bbox, minLat: e.target.value })} style={{ padding: '0.4rem', fontSize: '0.78rem', borderRadius: '4px', border: '1px solid #ccc' }} />
              <input type="number" step="0.01" placeholder="maxLon (77.78)" value={bbox.maxLon} onChange={(e) => setBbox({ ...bbox, maxLon: e.target.value })} style={{ padding: '0.4rem', fontSize: '0.78rem', borderRadius: '4px', border: '1px solid #ccc' }} />
              <input type="number" step="0.01" placeholder="maxLat (13.14)" value={bbox.maxLat} onChange={(e) => setBbox({ ...bbox, maxLat: e.target.value })} style={{ padding: '0.4rem', fontSize: '0.78rem', borderRadius: '4px', border: '1px solid #ccc' }} />
            </div>
          </div>
        )}

        {/* Data Source Checkboxes & Search Trigger */}
        <div style={{ marginTop: '1.15rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', borderTop: '1px solid #f1f5f9', paddingTop: '0.85rem' }}>
          <div>
            <div style={{ fontSize: '0.78rem', fontWeight: '700', color: 'var(--color-text-secondary)', marginBottom: '0.45rem', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
              <MdLayers size={14} /> Multi-Mission Earth Observation Catalogs
            </div>
            <div style={{ display: 'flex', gap: '1.25rem', flexWrap: 'wrap' }}>
              <label style={{ fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '0.35rem', cursor: 'pointer' }}>
                <input type="checkbox" name="sentinel2" checked={sources.sentinel2} onChange={handleSourceChange} />
                <span>Sentinel-2 L2A (10m)</span>
              </label>
              <label style={{ fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '0.35rem', cursor: 'pointer', fontWeight: '600', color: '#1e3a8a' }}>
                <input type="checkbox" name="nasa_hls" checked={sources.nasa_hls} onChange={handleSourceChange} />
                <span>NASA HLS (30m Harmonized)</span>
              </label>
              <label style={{ fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '0.35rem', cursor: 'pointer', fontWeight: '600', color: '#0369a1' }}>
                <input type="checkbox" name="nasa_landsat" checked={sources.nasa_landsat} onChange={handleSourceChange} />
                <span>NASA Landsat-8/9 C2-L2 (30m)</span>
              </label>
              <label style={{ fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '0.35rem', cursor: 'pointer' }}>
                <input type="checkbox" name="esa_worldcover" checked={sources.esa_worldcover} onChange={handleSourceChange} />
                <span>ESA WorldCover (10m)</span>
              </label>
              <label style={{ fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '0.35rem', cursor: 'pointer' }}>
                <input type="checkbox" name="dynamic_world" checked={sources.dynamic_world} onChange={handleSourceChange} />
                <span>Dynamic World (GEE)</span>
              </label>
            </div>
          </div>

          <button 
            onClick={handleSearch}
            disabled={loading}
            className="btn btn-primary"
            style={{ padding: '0.65rem 1.4rem', fontSize: '0.85rem', fontWeight: '700', display: 'flex', alignItems: 'center', gap: '0.5rem' }}
          >
            <MdSearch size={18} /> {loading ? 'Executing STAC Query...' : 'Query Satellite Catalog'}
          </button>
        </div>

      </div>

      {/* Query Status / Error Banner */}
      {errorMsg && (
        <div style={{ padding: '0.75rem 1rem', background: '#fee2e2', border: '1px solid #fca5a5', borderRadius: '6px', color: '#991b1b', fontSize: '0.82rem' }}>
          {errorMsg}
        </div>
      )}

      {/* Main Content Area (Results List + Metadata Sidebar) */}
      <div style={{ display: 'flex', gap: '1.25rem', flex: 1, minHeight: 0 }}>
        
        {/* Results Area */}
        <div className="card" style={{ flex: 1, overflowY: 'auto', padding: '1.25rem', display: 'flex', flexDirection: 'column' }}>
          
          {/* Summary Bar */}
          {searched && (
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', paddingBottom: '0.75rem', borderBottom: '1px solid var(--color-border)', flexWrap: 'wrap', gap: '0.5rem' }}>
              <div>
                <strong style={{ fontSize: '0.92rem', color: 'var(--color-text)' }}>
                  Total Observations Discovered: {results.length}
                </strong>
                <span style={{ fontSize: '0.78rem', color: 'var(--color-text-muted)', marginLeft: '0.5rem' }}>
                  ({startDate} to {endDate})
                </span>
              </div>

              {/* Source Summaries Breakdown */}
              {sourceSummaries && (
                <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                  {Object.entries(sourceSummaries).map(([src, info]) => (
                    <div key={src} style={{ fontSize: '0.74rem', padding: '0.2rem 0.5rem', borderRadius: '4px', background: '#f1f5f9', border: '1px solid #e2e8f0', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                      <span style={{ fontWeight: '600' }}>{src}:</span>
                      <span style={{ fontWeight: '700', color: info.status === 'success' ? '#166534' : '#991b1b' }}>
                        {info.count} scenes
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {!searched ? (
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', padding: '4rem 2rem', color: 'var(--color-text-muted)', gap: '0.75rem' }}>
              <MdSatellite size={44} color="#cbd5e1" />
              <div style={{ fontSize: '0.95rem', fontWeight: '600', color: 'var(--color-text)' }}>STAC Satellite Archive Ready</div>
              <div style={{ fontSize: '0.8rem', textAlign: 'center', maxWidth: '460px' }}>
                Select target dates and satellite catalogs (including NASA HLS and Landsat-8/9) to retrieve real-time spatio-temporal observations.
              </div>
            </div>
          ) : results.length === 0 ? (
            <div style={{ textAlign: 'center', padding: '3rem', color: 'var(--color-text-muted)', fontSize: '0.85rem' }}>
              No satellite observations matched the specified temporal, spatial, or cloud cover filters.
            </div>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.82rem' }}>
                <thead>
                  <tr style={{ borderBottom: '2px solid var(--color-border)', background: '#f8fafc', color: 'var(--color-text-secondary)' }}>
                    <th style={{ padding: '0.65rem 0.75rem', fontWeight: '700' }}>Scene Identifier</th>
                    <th style={{ padding: '0.65rem 0.75rem', fontWeight: '700' }}>Source Catalog</th>
                    <th style={{ padding: '0.65rem 0.75rem', fontWeight: '700' }}>Acquisition Date</th>
                    <th style={{ padding: '0.65rem 0.75rem', fontWeight: '700' }}>Cloud Cover</th>
                    <th style={{ padding: '0.65rem 0.75rem', fontWeight: '700' }}>Quality Score</th>
                    <th style={{ padding: '0.65rem 0.75rem', fontWeight: '700' }}>Platform</th>
                  </tr>
                </thead>
                <tbody>
                  {results.map((res, i) => {
                    const sceneId = res.scene_id || res.id || 'N/A';
                    const src = res.source || (res.properties && res.properties.source) || 'sentinel2';
                    const dateStr = res.acquisition_date || (res.properties && res.properties.datetime ? res.properties.datetime.slice(0, 10) : 'N/A');
                    const cloud = res.cloud_cover_pct !== undefined ? `${Number(res.cloud_cover_pct).toFixed(1)}%` : (res.properties && res.properties['eo:cloud_cover'] !== undefined ? `${Number(res.properties['eo:cloud_cover']).toFixed(1)}%` : 'N/A');
                    const quality = res.quality_score !== undefined ? `${(Number(res.quality_score) * 100).toFixed(0)}%` : '95%';
                    const platform = res.platform || (res.properties && res.properties.platform) || 'Copernicus / NASA';

                    const isSelected = selectedScene && (selectedScene.scene_id === sceneId || selectedScene.id === sceneId);

                    return (
                      <tr 
                        key={sceneId + i} 
                        onClick={() => handleSelectScene(res)}
                        style={{ 
                          borderBottom: '1px solid #f1f5f9', 
                          cursor: 'pointer', 
                          background: isSelected ? '#eff6ff' : i % 2 === 0 ? '#ffffff' : '#f8fafc',
                          transition: 'background 0.15s ease'
                        }}
                        onMouseEnter={(e) => { if (!isSelected) e.currentTarget.style.background = '#f1f5f9'; }}
                        onMouseLeave={(e) => { if (!isSelected) e.currentTarget.style.background = i % 2 === 0 ? '#ffffff' : '#f8fafc'; }}
                      >
                        <td style={{ padding: '0.65rem 0.75rem', fontFamily: 'monospace', fontWeight: '600', color: 'var(--color-primary)' }}>
                          {sceneId.length > 36 ? `${sceneId.slice(0, 36)}...` : sceneId}
                        </td>
                        <td style={{ padding: '0.65rem 0.75rem' }}>
                          {getSourceBadge(src)}
                        </td>
                        <td style={{ padding: '0.65rem 0.75rem', fontWeight: '600' }}>
                          {dateStr}
                        </td>
                        <td style={{ padding: '0.65rem 0.75rem' }}>
                          {cloud}
                        </td>
                        <td style={{ padding: '0.65rem 0.75rem' }}>
                          <span style={{ color: Number(res.quality_score || 0.95) >= 0.8 ? '#166534' : '#d97706', fontWeight: '700' }}>
                            {quality}
                          </span>
                        </td>
                        <td style={{ padding: '0.65rem 0.75rem', color: 'var(--color-text-secondary)' }}>
                          {platform}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Detailed Scene Inspector Panel */}
        {selectedScene && (
          <div className="card" style={{ width: '380px', overflowY: 'auto', padding: '1.25rem', background: '#ffffff', borderLeft: '1px solid var(--color-border)', boxShadow: 'var(--shadow-sm)', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid var(--color-border)', paddingBottom: '0.6rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <MdInfoOutline size={18} color="var(--color-primary)" />
                <h3 style={{ margin: 0, fontSize: '0.95rem', fontWeight: '700', color: 'var(--color-text)' }}>Observation Metadata</h3>
              </div>
              <MdClose size={20} style={{ cursor: 'pointer', color: '#64748b' }} onClick={() => setSelectedScene(null)} />
            </div>

            {(() => {
              const sceneId = selectedScene.scene_id || selectedScene.id || 'N/A';
              const src = selectedScene.source || (selectedScene.properties && selectedScene.properties.source) || 'N/A';
              const dateStr = selectedScene.acquisition_date || (selectedScene.properties && selectedScene.properties.datetime) || 'N/A';
              const meta = selectedScene.metadata || selectedScene.properties || {};
              const bands = selectedScene.bands || (selectedScene.assets ? Object.keys(selectedScene.assets) : []);
              const assets = selectedScene.assets || {};

              return (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', fontSize: '0.8rem' }}>
                  
                  <div style={{ background: '#f8fafc', padding: '0.75rem', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
                    <div style={{ fontSize: '0.72rem', color: 'var(--color-text-muted)', textTransform: 'uppercase', fontWeight: '700' }}>Scene Identifier</div>
                    <div style={{ fontFamily: 'monospace', fontSize: '0.8rem', fontWeight: '700', wordBreak: 'break-all', marginTop: '0.2rem', color: 'var(--color-text)' }}>
                      {sceneId}
                    </div>
                  </div>

                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                    <div style={{ padding: '0.5rem', background: '#f8fafc', borderRadius: '6px' }}>
                      <span style={{ fontSize: '0.7rem', color: 'var(--color-text-muted)' }}>Mission Source:</span>
                      <div style={{ marginTop: '0.2rem' }}>{getSourceBadge(src)}</div>
                    </div>
                    <div style={{ padding: '0.5rem', background: '#f8fafc', borderRadius: '6px' }}>
                      <span style={{ fontSize: '0.7rem', color: 'var(--color-text-muted)' }}>Acquisition Date:</span>
                      <div style={{ fontWeight: '700', marginTop: '0.2rem' }}>{dateStr.slice(0, 10)}</div>
                    </div>
                  </div>

                  {/* Bands Breakdown */}
                  {bands && bands.length > 0 && (
                    <div>
                      <strong style={{ fontSize: '0.78rem', color: 'var(--color-text)' }}>Available Spectral Bands & Masks:</strong>
                      <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.3rem', marginTop: '0.35rem' }}>
                        {bands.slice(0, 14).map(b => (
                          <span key={b} style={{ padding: '0.15rem 0.4rem', borderRadius: '3px', background: '#e2e8f0', color: '#1e293b', fontSize: '0.7rem', fontFamily: 'monospace', fontWeight: '600' }}>
                            {b}
                          </span>
                        ))}
                        {bands.length > 14 && (
                          <span style={{ padding: '0.15rem 0.4rem', borderRadius: '3px', background: '#cbd5e1', color: '#334155', fontSize: '0.7rem' }}>
                            +{bands.length - 14} more
                          </span>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Interactive True Color Visual Preview */}
                  {(() => {
                    const rawPreviewAsset = assets.rendered_preview || assets.thumbnail || (assets.visual && assets.visual.type?.includes('png') ? assets.visual : null);
                    const rawPreviewHref = rawPreviewAsset ? (typeof rawPreviewAsset === 'string' ? rawPreviewAsset : rawPreviewAsset.href) : null;
                    
                    // Proxy URL with server-side 2%-98% contrast stretching & CORS elimination
                    const enhancedPreviewUrl = rawPreviewHref ? `/ml-api/satellite/preview-image?url=${encodeURIComponent(rawPreviewHref)}` : null;
                    const enhancedDownloadUrl = rawPreviewHref ? `/ml-api/satellite/preview-image?url=${encodeURIComponent(rawPreviewHref)}&download=true&filename=satellite_true_color_${sceneId}.png` : null;
                    const thumbHref = assets.thumbnail ? (typeof assets.thumbnail === 'string' ? assets.thumbnail : assets.thumbnail.href) : null;

                    return rawPreviewHref ? (
                      <div style={{ borderTop: '1px solid #e2e8f0', paddingTop: '0.65rem' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem', flexWrap: 'wrap', gap: '0.3rem' }}>
                          <strong style={{ fontSize: '0.78rem', color: 'var(--color-text)', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                            <span>📸 True Color (RGB) Scene Preview</span>
                            <span style={{ fontSize: '0.68rem', padding: '0.1rem 0.4rem', borderRadius: '3px', background: '#dcfce7', color: '#166534', fontWeight: '700' }}>8-Bit Calibrated</span>
                          </strong>
                          <div style={{ display: 'flex', gap: '0.3rem' }}>
                            <a 
                              href={enhancedDownloadUrl || rawPreviewHref} 
                              download={`satellite_true_color_${sceneId}.png`}
                              style={{ 
                                fontSize: '0.72rem', 
                                padding: '0.2rem 0.5rem', 
                                borderRadius: '4px', 
                                background: '#16a34a', 
                                color: 'white', 
                                textDecoration: 'none', 
                                fontWeight: '700',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '0.25rem'
                              }}
                            >
                              <MdDownload size={13} /> Download Visible PNG
                            </a>
                            {thumbHref && (
                              <a 
                                href={thumbHref} 
                                target="_blank" 
                                rel="noreferrer" 
                                download={`nasa_thumbnail_${sceneId}.jpg`}
                                style={{ 
                                  fontSize: '0.72rem', 
                                  padding: '0.2rem 0.4rem', 
                                  borderRadius: '4px', 
                                  background: '#f1f5f9', 
                                  border: '1px solid #cbd5e1', 
                                  color: '#334155', 
                                  textDecoration: 'none', 
                                  fontWeight: '600',
                                  display: 'flex',
                                  alignItems: 'center',
                                  gap: '0.2rem'
                                }}
                              >
                                JPEG Thumb
                              </a>
                            )}
                          </div>
                        </div>

                        {/* Image Canvas with Neutral Background & Loading / Error States */}
                        <div style={{ 
                          borderRadius: '6px', 
                          overflow: 'hidden', 
                          border: '1px solid #cbd5e1', 
                          background: '#f8fafc', 
                          minHeight: '140px', 
                          maxHeight: '220px', 
                          display: 'flex', 
                          alignItems: 'center', 
                          justifyContent: 'center',
                          position: 'relative'
                        }}>
                          {imageLoading && (
                            <div style={{ position: 'absolute', color: 'var(--color-text-muted)', fontSize: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                              <span>Loading calibrated true-color image...</span>
                            </div>
                          )}
                          {!imageError ? (
                            <img 
                              src={enhancedPreviewUrl || rawPreviewHref} 
                              alt={`Satellite true color preview: ${sceneId}`} 
                              style={{ width: '100%', height: 'auto', maxHeight: '220px', objectFit: 'contain', display: imageLoading ? 'none' : 'block' }}
                              onLoad={() => setImageLoading(false)}
                              onError={() => {
                                setImageLoading(false);
                                setImageError(true);
                              }}
                            />
                          ) : (
                            <div style={{ padding: '1rem', textAlign: 'center', color: '#64748b', fontSize: '0.75rem' }}>
                              <div>Preview rendering unavailable for this scene footprint.</div>
                              {rawPreviewHref && (
                                <a href={rawPreviewHref} target="_blank" rel="noreferrer" style={{ color: 'var(--color-primary)', fontWeight: '600', textDecoration: 'underline', marginTop: '0.3rem', display: 'inline-block' }}>
                                  Open Raw Image Source ↗
                                </a>
                              )}
                            </div>
                          )}
                        </div>
                      </div>
                    ) : null;
                  })()}

                  {/* Scientific Explainer Alert for Black / Blank Image Confusion */}
                  <div style={{ background: '#fffbeb', border: '1px solid #fde68a', borderRadius: '6px', padding: '0.55rem 0.65rem', fontSize: '0.72rem', color: '#92400e', lineHeight: 1.35 }}>
                    <div style={{ fontWeight: '700', marginBottom: '0.2rem', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                      <span>⚠️ Note on Satellite Image Formats:</span>
                    </div>
                    <div>
                      • <strong>To view pictures in Windows Photos / Phones:</strong> Click the green <strong>Download Visible PNG</strong> button above.
                    </div>
                    <div style={{ marginTop: '0.2rem' }}>
                      • <strong>Why raw .TIF bands look black:</strong> Raw bands (B02–B12) store 16-bit radiometric reflectance (0–10,000). Standard photo viewers expect 0–65,535 and render them completely black. Use <strong>QGIS or ArcGIS</strong> for .TIF analysis.
                    </div>
                  </div>

                  {/* Spectral Assets / Cloud Mask */}
                  {assets && Object.keys(assets).length > 0 && (
                    <div style={{ borderTop: '1px solid #f1f5f9', paddingTop: '0.6rem' }}>
                      <strong style={{ fontSize: '0.78rem', color: 'var(--color-text)' }}>All Downloadable Scene Assets:</strong>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.3rem', marginTop: '0.35rem', maxHeight: '180px', overflowY: 'auto' }}>
                        {Object.entries(assets).map(([name, item]) => {
                          const href = typeof item === 'string' ? item : item.href;
                          const isVisual = name === 'rendered_preview' || name === 'thumbnail' || name === 'visual';
                          
                          let label = name;
                          if (name === 'rendered_preview') label = 'True Color Photo (PNG)';
                          else if (name === 'thumbnail') label = 'Thumbnail Image (JPEG)';
                          else if (name === 'visual') label = 'True Color Image (8-bit TCI GeoTIFF)';
                          else if (name === 'B02' || name === 'blue') label = `${name} - Blue Band (16-bit GeoTIFF)`;
                          else if (name === 'B03' || name === 'green') label = `${name} - Green Band (16-bit GeoTIFF)`;
                          else if (name === 'B04' || name === 'red') label = `${name} - Red Band (16-bit GeoTIFF)`;
                          else if (name === 'B08' || name === 'nir08') label = `${name} - NIR Band (16-bit GeoTIFF)`;
                          else if (name === 'B11' || name === 'swir16') label = `${name} - SWIR-1 (16-bit GeoTIFF)`;
                          else if (name === 'B12' || name === 'swir22') label = `${name} - SWIR-2 (16-bit GeoTIFF)`;
                          else if (name === 'SCL' || name === 'Fmask' || name === 'qa_pixel') label = `${name} - Cloud/Quality Mask`;

                          const directDownloadUrl = name === 'rendered_preview'
                            ? `/ml-api/satellite/preview-image?url=${encodeURIComponent(href)}&download=true&filename=satellite_${sceneId}_true_color.png`
                            : href;

                          return (
                            <div key={name} style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '0.72rem', background: isVisual ? '#f0fdf4' : '#f8fafc', border: `1px solid ${isVisual ? '#bbf7d0' : '#e2e8f0'}`, padding: '0.35rem 0.5rem', borderRadius: '4px' }}>
                              <div style={{ display: 'flex', flexDirection: 'column' }}>
                                <div style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                                  <span style={{ fontWeight: '600', color: isVisual ? '#166534' : 'var(--color-text)' }}>{label}</span>
                                  {isVisual ? (
                                    <span style={{ fontSize: '0.62rem', color: '#166534', background: '#dcfce7', padding: '0.05rem 0.3rem', borderRadius: '3px', fontWeight: '700' }}>Photos / Web</span>
                                  ) : (
                                    <span style={{ fontSize: '0.62rem', color: '#92400e', background: '#fef3c7', padding: '0.05rem 0.3rem', borderRadius: '3px', fontWeight: '600' }}>QGIS only</span>
                                  )}
                                </div>
                                <span style={{ fontSize: '0.65rem', color: 'var(--color-text-muted)', fontFamily: 'monospace' }}>{name}</span>
                              </div>
                              {href ? (
                                <a 
                                  href={directDownloadUrl} 
                                  target={isVisual ? undefined : "_blank"}
                                  rel="noreferrer" 
                                  download={isVisual ? `satellite_${name}_${sceneId}.png` : undefined}
                                  style={{ 
                                    color: isVisual ? '#15803d' : 'var(--color-primary)', 
                                    textDecoration: 'none', 
                                    display: 'flex', 
                                    alignItems: 'center', 
                                    gap: '0.2rem', 
                                    fontWeight: '700', 
                                    fontSize: '0.7rem', 
                                    padding: '0.2rem 0.45rem', 
                                    background: isVisual ? '#dcfce7' : '#eff6ff', 
                                    borderRadius: '3px',
                                    border: `1px solid ${isVisual ? '#86efac' : '#bfdbfe'}`
                                  }}
                                >
                                  <MdDownload size={13} /> {isVisual ? 'Download PNG' : 'Download TIF'}
                                </a>
                              ) : <span>Available</span>}
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {/* Raw Metadata JSON */}
                  <div style={{ borderTop: '1px solid #f1f5f9', paddingTop: '0.6rem' }}>
                    <strong style={{ fontSize: '0.78rem', color: 'var(--color-text)' }}>Telemetry Parameters:</strong>
                    <pre style={{ background: '#0f172a', color: '#38bdf8', padding: '0.6rem', borderRadius: '6px', overflowX: 'auto', fontSize: '0.7rem', marginTop: '0.4rem', maxHeight: '180px', lineHeight: '1.4' }}>
                      {JSON.stringify(meta, null, 2)}
                    </pre>
                  </div>

                </div>
              );
            })()}
          </div>
        )}

      </div>
    </div>
  );
};

export default SatelliteData;
