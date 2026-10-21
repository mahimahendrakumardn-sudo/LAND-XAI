import React from 'react';
import { useFilters } from '../../context/FilterContext';
import { MdLayers, MdDateRange, MdPublic, MdSecurity, MdCategory } from 'react-icons/md';

const Sidebar = () => {
  const { filters, updateFilters } = useFilters();

  const handleLayerToggle = (layer) => {
    const isActive = filters.activeLayers.includes(layer);
    let newLayers = [...filters.activeLayers];
    if (isActive) {
      newLayers = newLayers.filter(l => l !== layer);
    } else {
      newLayers.push(layer);
    }
    updateFilters({ activeLayers: newLayers });
  };

  const handleLulcToggle = (cls) => {
    const isActive = filters.lulcClasses.includes(cls);
    let newClasses = [...filters.lulcClasses];
    if (isActive) {
      newClasses = newClasses.filter(c => c !== cls);
    } else {
      newClasses.push(cls);
    }
    updateFilters({ lulcClasses: newClasses });
  };

  return (
    <aside className="app-sidebar">
      {/* Study Jurisdiction Section */}
      <div>
        <div className="sidebar-section-title">
          <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <MdPublic size={15} color="#2563eb" /> Study Jurisdiction
          </span>
          <span style={{ fontSize: '0.68rem', color: '#2563eb', fontWeight: 'bold' }}>31 Districts</span>
        </div>
        
        <div className="form-group">
          <select 
            className="form-select" 
            value={filters.studyAreaId} 
            onChange={(e) => updateFilters({ studyAreaId: e.target.value })}
            style={{ fontWeight: '600' }}
          >
            <option value="karnataka">Karnataka (Entire State - All 31 Districts)</option>
            
            <optgroup label="📍 Bengaluru Division (9 Districts)">
              <option value="bengaluru">Bengaluru Urban (Metropolitan)</option>
              <option value="bengaluru_rural">Bengaluru Rural (Aviation/Logistics)</option>
              <option value="ramanagara">Ramanagara (Silk/Expressway)</option>
              <option value="chikkaballapur">Chikkaballapur (Agro-Tech)</option>
              <option value="kolar">Kolar (Industrial Belt)</option>
              <option value="tumakuru">Tumakuru (Smart City / Solar)</option>
              <option value="chitradurga">Chitradurga (Renewable / Science)</option>
              <option value="davanagere">Davanagere (Agro-Processing)</option>
              <option value="shivamogga">Shivamogga (Malnad Forest Buffer)</option>
            </optgroup>

            <optgroup label="📍 Mysuru Division (8 Districts)">
              <option value="mysuru">Mysuru (Heritage Corridor)</option>
              <option value="chamarajanagar">Chamarajanagar (Bandipur Buffer)</option>
              <option value="mandya">Mandya (Cauvery Basin / Sugar)</option>
              <option value="hassan">Hassan (Malnad Gateway)</option>
              <option value="kodagu">Kodagu - Coorg (Hill Ecology)</option>
              <option value="chikkamagaluru">Chikkamagaluru (Bhadra Catchment)</option>
              <option value="udupi">Udupi (Coastal / CRZ)</option>
              <option value="dakshina_kannada">Dakshina Kannada - Mangaluru (Deepwater Port)</option>
            </optgroup>

            <optgroup label="📍 Belagavi Division (7 Districts)">
              <option value="belagavi">Belagavi (Industrial / Sugar Basin)</option>
              <option value="bagalkote">Bagalkote (Heritage / Almatti)</option>
              <option value="vijayapura">Vijayapura (Krishna Basin)</option>
              <option value="dharwad">Dharwad - Hubballi (Commercial Nexus)</option>
              <option value="gadag">Gadag (Wind Energy Belt)</option>
              <option value="haveri">Haveri (Byadagi Agri Heartland)</option>
              <option value="uttara_kannada">Uttara Kannada - Karwar (Rainforest & Naval)</option>
            </optgroup>

            <optgroup label="📍 Kalaburagi Division (7 Districts)">
              <option value="kalaburagi">Kalaburagi (Cement & Minerals)</option>
              <option value="bidar">Bidar (Crown Plateau)</option>
              <option value="yadgir">Yadgir (Krishna Doab Agro-Hub)</option>
              <option value="raichur">Raichur (Thermal & Rice Bowl)</option>
              <option value="koppal">Koppal (Anegundi Heritage)</option>
              <option value="ballari">Ballari (Mining Heartland)</option>
              <option value="vijayanagara">Vijayanagara - Hampi (UNESCO Zone)</option>
            </optgroup>
          </select>
        </div>

        <div className="form-group">
          <label className="form-label" style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
            <MdDateRange size={14} color="#64748b" /> Temporal Horizon
          </label>
          <div className="flex gap-1">
            <input 
              type="date" 
              className="form-input" 
              style={{ flex: 1, fontSize: '0.8rem' }}
              value={filters.dateRange.start}
              onChange={(e) => updateFilters({ dateRange: { ...filters.dateRange, start: e.target.value }})}
            />
            <input 
              type="date" 
              className="form-input" 
              style={{ flex: 1, fontSize: '0.8rem' }}
              value={filters.dateRange.end}
              onChange={(e) => updateFilters({ dateRange: { ...filters.dateRange, end: e.target.value }})}
            />
          </div>
        </div>
      </div>

      {/* LULC Taxonomy Classes */}
      <div>
        <div className="sidebar-section-title">
          <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <MdCategory size={15} color="#059669" /> LULC Taxonomy
          </span>
          <span style={{ fontSize: '0.68rem', color: '#64748b' }}>6 Classes</span>
        </div>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
          {[
            { name: 'Built-up', color: '#e41a1c' },
            { name: 'Cropland', color: '#ffd700' },
            { name: 'Tree/Forest', color: '#4daf4a' },
            { name: 'Grassland', color: '#a6d854' },
            { name: 'Water', color: '#377eb8' },
            { name: 'Bare', color: '#d2b48c' }
          ].map(item => (
            <div className="checkbox-group" key={item.name}>
              <input 
                type="checkbox" 
                id={`lulc-${item.name}`} 
                checked={filters.lulcClasses.includes(item.name)}
                onChange={() => handleLulcToggle(item.name)}
              />
              <label 
                htmlFor={`lulc-${item.name}`} 
                style={{ 
                  fontSize: '0.82rem', 
                  display: 'flex', 
                  alignItems: 'center', 
                  gap: '0.45rem', 
                  cursor: 'pointer',
                  color: 'var(--color-text)' 
                }}
              >
                <span style={{ width: '8px', height: '8px', borderRadius: '50%', backgroundColor: item.color }}></span>
                <span>{item.name}</span>
              </label>
            </div>
          ))}
        </div>
      </div>

      {/* Risk Stratification */}
      <div>
        <div className="sidebar-section-title">
          <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <MdSecurity size={15} color="#d97706" /> Risk Stratification
          </span>
        </div>
        <select 
          className="form-select"
          value={filters.riskLevel}
          onChange={(e) => updateFilters({ riskLevel: e.target.value })}
          style={{ width: '100%' }}
        >
          <option value="All">All Risk Strata</option>
          <option value="High">High Risk (&ge; 0.70)</option>
          <option value="Medium">Medium Risk (0.40–0.70)</option>
          <option value="Low">Low Risk (&lt; 0.40)</option>
        </select>
      </div>

      {/* GIS Overlays */}
      <div>
        <div className="sidebar-section-title">
          <span style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <MdLayers size={15} color="#0284c7" /> Geospatial Layers
          </span>
        </div>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
          {['Current LULC', 'Historical LULC', 'Change Events', 'Risk', 'Hotspots', 'Alerts'].map(layer => (
            <div className="checkbox-group" key={layer}>
              <input 
                type="checkbox" 
                id={`layer-${layer}`}
                checked={filters.activeLayers.includes(layer)}
                onChange={() => handleLayerToggle(layer)}
              />
              <label 
                htmlFor={`layer-${layer}`} 
                style={{ fontSize: '0.82rem', cursor: 'pointer', color: 'var(--color-text)' }}
              >
                {layer}
              </label>
            </div>
          ))}
        </div>
      </div>

      {/* Apply Button */}
      <div style={{ marginTop: 'auto', paddingTop: '0.75rem', borderTop: '1px solid var(--color-border)' }}>
        <button className="btn btn-primary btn-block">
          Sync GIS Filters
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;
