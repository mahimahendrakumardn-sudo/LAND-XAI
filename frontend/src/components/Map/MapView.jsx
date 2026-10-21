import React, { useState, useEffect } from 'react';
import {
  MapContainer, TileLayer, Marker, Popup, ScaleControl, ZoomControl,
  CircleMarker, Polygon, GeoJSON, useMapEvents, useMap
} from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import {
  MdTimeline, MdLayers, MdCompareArrows, MdSearch, MdClose,
  MdWarning, MdLocalFireDepartment, MdTrendingUp, MdNotificationsActive,
  MdCheckCircle, MdInfo, MdAutoMode, MdBolt, MdRefresh
} from 'react-icons/md';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer } from 'recharts';
import { gisApi, pipelineApi } from '../../services/mlApi';
import { useFilters } from '../../context/FilterContext';
import MapLegend from './MapLegend';

// Fix Leaflet marker icon issue in React
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

// Map click handler component for spatial point inspection
const MapClickHandler = ({ onMapClick, inspectActive }) => {
  useMapEvents({
    click(e) {
      if (inspectActive && onMapClick) {
        onMapClick(e.latlng);
      }
    }
  });
  return null;
};

// Karnataka Statewide Study Areas Coordinates & Default Zooms (All 31 Districts + Statewide)
const STUDY_AREA_COORDINATES = {
  // State
  karnataka: { center: [15.3173, 75.7139], zoom: 7 },
  
  // Bengaluru Division (9)
  bengaluru: { center: [12.9716, 77.5946], zoom: 11 },
  bengaluru_rural: { center: [13.2300, 77.5300], zoom: 11 },
  ramanagara: { center: [12.7150, 77.2810], zoom: 11 },
  chikkaballapur: { center: [13.4355, 77.7275], zoom: 11 },
  kolar: { center: [13.1367, 78.1291], zoom: 11 },
  tumakuru: { center: [13.3409, 77.1010], zoom: 10 },
  chitradurga: { center: [14.2251, 76.3980], zoom: 10 },
  davanagere: { center: [14.4644, 75.9218], zoom: 11 },
  shivamogga: { center: [13.9299, 75.5681], zoom: 10 },

  // Mysuru Division (8)
  mysuru: { center: [12.2958, 76.6394], zoom: 11 },
  chamarajanagar: { center: [11.9261, 76.9437], zoom: 10 },
  mandya: { center: [12.5218, 76.8951], zoom: 11 },
  hassan: { center: [13.0033, 76.1004], zoom: 10 },
  kodagu: { center: [12.3375, 75.8069], zoom: 11 },
  chikkamagaluru: { center: [13.3153, 75.7754], zoom: 10 },
  udupi: { center: [13.3409, 74.7421], zoom: 11 },
  dakshina_kannada: { center: [12.8700, 75.0500], zoom: 11 },

  // Belagavi Division (7)
  belagavi: { center: [15.8497, 74.4977], zoom: 10 },
  bagalkote: { center: [16.1691, 75.6615], zoom: 11 },
  vijayapura: { center: [16.8302, 75.7100], zoom: 10 },
  dharwad: { center: [15.3647, 75.0854], zoom: 11 },
  gadag: { center: [15.4167, 75.6333], zoom: 11 },
  haveri: { center: [14.7970, 75.3986], zoom: 11 },
  uttara_kannada: { center: [14.7950, 74.4500], zoom: 10 },

  // Kalaburagi Division (7)
  kalaburagi: { center: [17.3297, 76.8343], zoom: 10 },
  bidar: { center: [17.9104, 77.5199], zoom: 11 },
  yadgir: { center: [16.7700, 77.1400], zoom: 11 },
  raichur: { center: [16.2076, 77.3463], zoom: 10 },
  koppal: { center: [15.3456, 76.1554], zoom: 11 },
  ballari: { center: [15.1394, 76.9214], zoom: 11 },
  vijayanagara: { center: [15.2689, 76.3909], zoom: 11 }
};

// Auto-fly to study area upon selection
const MapRecenter = ({ studyAreaId }) => {
  const map = useMap();
  useEffect(() => {
    const target = STUDY_AREA_COORDINATES[studyAreaId] || STUDY_AREA_COORDINATES.bengaluru;
    if (target && map) {
      map.flyTo(target.center, target.zoom, { duration: 1.5 });
    }
  }, [studyAreaId, map]);
  return null;
};

const MapView = () => {
  const { filters } = useFilters();
  // Timeline state (2022 to 2026)
  const [selectedYear, setSelectedYear] = useState(2026);
  const [layersData, setLayersData] = useState(null);
  const [loadingLayers, setLoadingLayers] = useState(false);

  // Layer visibility toggles
  const [showBoundary, setShowBoundary] = useState(true);
  const [showEvents, setShowEvents] = useState(true);
  const [showHotspots, setShowHotspots] = useState(true);
  const [showRiskStations, setShowRiskStations] = useState(true);
  const [showAlerts, setShowAlerts] = useState(true);

  // Point inspection state
  const [inspectActive, setInspectActive] = useState(false);
  const [inspectLoading, setInspectLoading] = useState(false);
  const [inspectResult, setInspectResult] = useState(null);
  const [clickedCoord, setClickedCoord] = useState(null);

  // Bi-temporal comparison state
  const [compareModalOpen, setCompareModalOpen] = useState(false);
  const [compareYearA, setCompareYearA] = useState(2022);
  const [compareYearB, setCompareYearB] = useState(2026);
  const [compareResult, setCompareResult] = useState(null);
  const [compareLoading, setCompareLoading] = useState(false);

  // Automated Karnataka Hotspot & Change Detection State
  const [autoUpdating, setAutoUpdating] = useState(false);
  const [autoUpdateMsg, setAutoUpdateMsg] = useState(null);
  const [scanStats, setScanStats] = useState(null);

  const center = [12.9716, 77.5946]; // Bengaluru Urban Center

  // Load vector layers when selectedYear or studyArea changes, and poll periodic updates
  useEffect(() => {
    loadVectorLayers();
    fetchAutoUpdateStatus();

    // Poll for background-detected changes every 45s
    const pollInterval = setInterval(() => {
      loadVectorLayers(false);
      fetchAutoUpdateStatus();
    }, 45000);

    return () => clearInterval(pollInterval);
  }, [selectedYear, filters?.studyAreaId]);

  const fetchAutoUpdateStatus = async () => {
    try {
      const s = await pipelineApi.getAutoUpdateStatus();
      setScanStats(s);
    } catch (e) {
      // background status check silent
    }
  };

  const loadVectorLayers = async (showSpinner = true) => {
    try {
      if (showSpinner) setLoadingLayers(true);
      const res = await gisApi.getLayers({
        epoch_year: selectedYear,
        study_area: filters?.studyAreaId || 'karnataka',
        include_events: true,
        include_hotspots: true,
        include_risk: true,
        include_alerts: true
      });
      setLayersData(res);
    } catch (err) {
      console.error('Failed to load GIS vector layers:', err);
    } finally {
      if (showSpinner) setLoadingLayers(false);
    }
  };

  const handleAutoUpdate = async () => {
    try {
      setAutoUpdating(true);
      setAutoUpdateMsg('⚡ Scanning Sentinel-2 satellite passes & detecting emerging hotspots across Karnataka...');
      const targetArea = filters?.studyAreaId || 'karnataka';
      const res = await pipelineApi.autoUpdateKarnataka({ study_area: targetArea });

      // Immediately refresh map layers
      await loadVectorLayers(false);
      await fetchAutoUpdateStatus();

      const newHs = res?.new_hotspots_count || 0;
      const newEv = res?.new_events_count || 0;
      const dist = res?.evaluated_district || 'Karnataka';

      setAutoUpdateMsg(`✅ Auto-Scan Complete: Registered ${newHs} new hotspot & ${newEv} verified change event in ${dist}! Total hotspots: ${res?.total_statewide_hotspots || 17}`);
      setTimeout(() => setAutoUpdateMsg(null), 7000);
    } catch (err) {
      console.error('Auto-update failed:', err);
      setAutoUpdateMsg('⚠️ Auto-update encountered an error: ' + (err.response?.data?.detail || err.message));
      setTimeout(() => setAutoUpdateMsg(null), 5000);
    } finally {
      setAutoUpdating(false);
    }
  };

  const handleMapClick = async (latlng) => {
    setClickedCoord([latlng.lat, latlng.lng]);
    try {
      setInspectLoading(true);
      const res = await gisApi.inspectPoint({
        latitude: latlng.lat,
        longitude: latlng.lng,
        max_distance_km: 25.0
      });
      setInspectResult(res);
    } catch (err) {
      console.error('Point inspection failed:', err);
      alert('Inspection failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setInspectLoading(false);
    }
  };

  const handleRunBiTemporal = async () => {
    try {
      setCompareLoading(true);
      const currentArea = filters?.studyAreaId || 'karnataka';
      const res = await gisApi.compareBiTemporal({
        year_a: parseInt(compareYearA),
        year_b: parseInt(compareYearB),
        study_area: currentArea
      });
      setCompareResult(res);
    } catch (err) {
      console.error('Bi-temporal comparison failed:', err);
      alert('Comparison failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setCompareLoading(false);
    }
  };

  // Helper colors
  const getRiskColor = (level) => {
    if (level === 'HIGH') return '#dc2626';
    if (level === 'MEDIUM') return '#f59e0b';
    return '#10b981';
  };

  const getHotspotColor = (level) => {
    if (level === 'HIGH') return '#ef4444';
    if (level === 'MEDIUM') return '#f97316';
    return '#84cc16';
  };

  return (
    <div style={{ height: '100%', width: '100%', position: 'relative', display: 'flex', flexDirection: 'column' }}>
      {/* Top GIS Toolbar */}
      <div
        style={{
          background: '#ffffff',
          padding: '10px 16px',
          borderBottom: '1px solid #e5e7eb',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '12px',
          zIndex: 10
        }}
      >
        {/* Timeline Epoch Slider */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span style={{ fontSize: '12px', fontWeight: 'bold', color: '#1e293b', display: 'flex', alignItems: 'center', gap: '4px' }}>
            <MdTimeline size={16} color="#1d4ed8" /> Epoch:
          </span>
          <input
            type="range"
            min="2022"
            max="2026"
            step="1"
            value={selectedYear}
            onChange={(e) => setSelectedYear(parseInt(e.target.value))}
            style={{ width: '110px', cursor: 'pointer' }}
          />
          <span style={{ background: '#1d4ed8', color: '#fff', padding: '2px 8px', borderRadius: '4px', fontSize: '12px', fontWeight: 'bold' }}>
            {selectedYear}
          </span>
        </div>

        {/* Dynamic Layer Toggles */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', fontSize: '12px' }}>
          <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer' }}>
            <input type="checkbox" checked={showBoundary} onChange={(e) => setShowBoundary(e.target.checked)} />
            Boundary
          </label>
          <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer', color: '#dc2626' }}>
            <input type="checkbox" checked={showEvents} onChange={(e) => setShowEvents(e.target.checked)} />
            Events ({layersData?.feature_counts?.events || 0})
          </label>
          <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer', color: '#ea580c' }}>
            <input type="checkbox" checked={showHotspots} onChange={(e) => setShowHotspots(e.target.checked)} />
            Hotspots ({layersData?.feature_counts?.hotspots || 0})
          </label>
          <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer', color: '#2563eb' }}>
            <input type="checkbox" checked={showRiskStations} onChange={(e) => setShowRiskStations(e.target.checked)} />
            Risk ({layersData?.feature_counts?.risk_stations || 0})
          </label>
          <label style={{ display: 'flex', alignItems: 'center', gap: '4px', cursor: 'pointer', color: '#9333ea' }}>
            <input type="checkbox" checked={showAlerts} onChange={(e) => setShowAlerts(e.target.checked)} />
            Alerts ({layersData?.feature_counts?.alerts || 0})
          </label>
        </div>

        {/* Action Tools: Auto-Update, Bi-Temporal & Point Inspect */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexWrap: 'wrap' }}>
          {/* Automated Karnataka Hotspot & Change Detector Trigger */}
          <button
            onClick={handleAutoUpdate}
            disabled={autoUpdating}
            title="Automatically scans multi-temporal satellite data and synthesizes new spatial hotspots & change events across Karnataka without manual coding"
            style={{
              padding: '6px 14px',
              borderRadius: '6px',
              fontSize: '12px',
              fontWeight: '600',
              cursor: autoUpdating ? 'not-allowed' : 'pointer',
              border: '1px solid #d97706',
              background: autoUpdating ? '#fef3c7' : 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
              color: autoUpdating ? '#92400e' : '#ffffff',
              display: 'flex',
              alignItems: 'center',
              gap: '6px',
              boxShadow: '0 1px 3px rgba(217, 119, 6, 0.3)',
              transition: 'all 0.2s'
            }}
          >
            <MdBolt size={15} />
            {autoUpdating ? 'Auto-Scanning...' : 'Auto-Update Karnataka'}
          </button>

          {/* Live Background Scanning Status Indicator */}
          <div
            title={`Background self-updating daemon active: runs every ${scanStats?.interval_seconds || 180}s. Total automated scans completed: ${scanStats?.total_scans_completed || 0}.`}
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '5px',
              fontSize: '11px',
              color: '#059669',
              background: '#ecfdf5',
              padding: '4px 8px',
              borderRadius: '12px',
              border: '1px solid #a7f3d0',
              fontWeight: '600'
            }}
          >
            <span
              style={{
                width: '7px',
                height: '7px',
                borderRadius: '50%',
                background: '#10b981',
                boxShadow: '0 0 6px #10b981',
                display: 'inline-block'
              }}
            />
            Auto-Detect: ACTIVE
          </div>

          <button
            onClick={() => setInspectActive(!inspectActive)}
            style={{
              padding: '6px 12px',
              borderRadius: '6px',
              fontSize: '12px',
              fontWeight: '600',
              cursor: 'pointer',
              border: '1px solid',
              borderColor: inspectActive ? '#16a34a' : '#cbd5e1',
              background: inspectActive ? '#dcfce7' : '#f8fafc',
              color: inspectActive ? '#15803d' : '#475569',
              display: 'flex',
              alignItems: 'center',
              gap: '4px'
            }}
          >
            <MdSearch size={14} />
            {inspectActive ? 'Click Map to Inspect' : 'Inspect Point'}
          </button>

          <button
            onClick={() => {
              setCompareModalOpen(true);
              if (!compareResult) handleRunBiTemporal();
            }}
            style={{
              padding: '6px 12px',
              borderRadius: '6px',
              fontSize: '12px',
              fontWeight: '600',
              cursor: 'pointer',
              border: 'none',
              background: '#1d4ed8',
              color: '#ffffff',
              display: 'flex',
              alignItems: 'center',
              gap: '4px'
            }}
          >
            <MdCompareArrows size={14} />
            Bi-Temporal Compare
          </button>
        </div>
      </div>

      {/* Floating Auto-Update Notification Banner */}
      {autoUpdateMsg && (
        <div
          style={{
            position: 'absolute',
            top: '56px',
            left: '50%',
            transform: 'translateX(-50%)',
            background: 'rgba(15, 23, 42, 0.95)',
            color: '#ffffff',
            padding: '8px 20px',
            borderRadius: '24px',
            fontSize: '12px',
            fontWeight: '600',
            boxShadow: '0 6px 20px rgba(0,0,0,0.3)',
            zIndex: 1000,
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            backdropFilter: 'blur(6px)',
            border: '1px solid rgba(255,255,255,0.2)'
          }}
        >
          <MdAutoMode size={16} color="#fbbf24" />
          {autoUpdateMsg}
        </div>
      )}

      {/* Leaflet Map Canvas */}
      <div style={{ flex: 1, width: '100%', position: 'relative' }}>
        <MapContainer
          center={center}
          zoom={10}
          style={{ height: '100%', width: '100%', zIndex: 1 }}
          zoomControl={false}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          <MapClickHandler onMapClick={handleMapClick} inspectActive={inspectActive} />
          <MapRecenter studyAreaId={filters?.studyAreaId} />

          {/* Layer 1: Boundary */}
          {showBoundary && layersData?.layers?.boundary && (
            <GeoJSON
              key={`boundary-${selectedYear}-${filters?.studyAreaId || 'karnataka'}`}
              data={layersData.layers.boundary}
              style={{
                color: '#2563eb',
                weight: 2,
                dashArray: '4, 4',
                fillColor: '#3b82f6',
                fillOpacity: 0.05
              }}
              onEachFeature={(feature, layer) => {
                const p = feature.properties || {};
                layer.bindPopup(`
                  <div style="font-size: 12px; min-width: 140px;">
                    <strong style="color: #1e3a8a; font-size: 13px;">${p.name || 'Administrative Extent'}</strong><br/>
                    <b>Division:</b> ${p.division || 'Karnataka'}<br/>
                    <b>Area:</b> ${p.area_sqkm ? p.area_sqkm.toLocaleString() + ' sq km' : 'N/A'}<br/>
                    <b>Status:</b> Spatial Monitoring Active
                  </div>
                `);
              }}
            />
          )}

          {/* Layer 2: Hotspot Polygons */}
          {showHotspots && layersData?.layers?.hotspots && (
            <GeoJSON
              key={`hotspots-${selectedYear}-${filters?.studyAreaId || 'karnataka'}`}
              data={layersData.layers.hotspots}
              style={(feature) => ({
                color: getHotspotColor(feature.properties?.level || feature.properties?.hotspot_level),
                weight: 2,
                fillColor: getHotspotColor(feature.properties?.level || feature.properties?.hotspot_level),
                fillOpacity: 0.25
              })}
              onEachFeature={(feature, layer) => {
                const p = feature.properties || {};
                layer.bindPopup(`
                  <div style="font-size: 12px; min-width: 160px;">
                    <strong style="color: #ef4444; font-size: 13px;">🔥 Hotspot: ${p.name || p.code}</strong><br/>
                    <b>District:</b> ${p.district_name || 'Statewide'}<br/>
                    <b>Level:</b> ${p.level || p.hotspot_level} | <b>Risk:</b> ${p.avg_risk_score || p.risk_score}<br/>
                    <b>Area:</b> ${p.area_hectares} ha | <b>Events:</b> ${p.event_count || 1}<br/>
                    <b>Dominant Vector:</b> ${p.dominant_transition || 'Cropland -> Built-up'}
                  </div>
                `);
              }}
            />
          )}

          {/* Layer 3: Risk Stations / Built-up Monitoring Points */}
          {showRiskStations && layersData?.layers?.risk_stations?.features?.map((st) => (
            <CircleMarker
              key={st.properties.station_id}
              center={[st.geometry.coordinates[1], st.geometry.coordinates[0]]}
              radius={8}
              fillColor={getRiskColor(st.properties.risk_level)}
              color="#ffffff"
              weight={1.5}
              opacity={1}
              fillOpacity={0.85}
              eventHandlers={{
                click: () => handleMapClick({ lat: st.geometry.coordinates[1], lng: st.geometry.coordinates[0] })
              }}
            >
              <Popup>
                <div style={{ fontSize: '12px' }}>
                  <strong style={{ color: '#1e293b' }}>{st.properties.station_name}</strong>
                  {st.properties.district_name && (
                    <span style={{ fontSize: '11px', color: '#64748b', marginLeft: '6px' }}>
                      ({st.properties.district_name})
                    </span>
                  )}<br />
                  <b>Zone:</b> {st.properties.zone}<br />
                  <b>3-Yr Risk:</b> <span style={{ color: getRiskColor(st.properties.risk_level), fontWeight: 'bold' }}>
                    {st.properties.risk_level} ({st.properties.risk_score})
                  </span><br />
                  <b>Current Class:</b> {st.properties.current_class}<br />
                  <b>Dominant Driver:</b> {st.properties.dominant_driver}
                </div>
              </Popup>
            </CircleMarker>
          ))}

          {/* Layer 4: Verified Change Events */}
          {showEvents && layersData?.layers?.events?.features?.map((ev) => (
            <Marker
              key={ev.properties.event_code}
              position={[ev.geometry.coordinates[1], ev.geometry.coordinates[0]]}
            >
              <Popup>
                <div style={{ fontSize: '12px' }}>
                  <strong style={{ color: '#dc2626' }}>Event: {ev.properties.event_code}</strong>
                  {ev.properties.district_name && (
                    <span style={{ fontSize: '11px', color: '#64748b', marginLeft: '6px' }}>
                      ({ev.properties.district_name})
                    </span>
                  )}<br />
                  <b>Transition:</b> {ev.properties.previous_class} ➔ {ev.properties.current_class}<br />
                  <b>Change Type:</b> {ev.properties.change_type} ({ev.properties.persistence_level})<br />
                  <b>Confidence:</b> {(ev.properties.confidence * 100).toFixed(1)}% | <b>Severity:</b> {ev.properties.severity}<br />
                  <b>Detected:</b> {ev.properties.first_detected_date || '2026'}
                </div>
              </Popup>
            </Marker>
          ))}

          {/* Layer 5: Early Warning Alerts */}
          {showAlerts && layersData?.layers?.alerts?.features?.map((al) => (
            <CircleMarker
              key={al.properties.trigger_id}
              center={[al.geometry.coordinates[1], al.geometry.coordinates[0]]}
              radius={11}
              fillColor="#9333ea"
              color="#ffffff"
              weight={2}
              opacity={1}
              fillOpacity={0.9}
            >
              <Popup>
                <div style={{ fontSize: '12px' }}>
                  <strong style={{ color: '#9333ea' }}>🚨 {al.properties.rule_name}</strong><br />
                  <b>Trigger ID:</b> {al.properties.trigger_id}<br />
                  <b>Severity:</b> {al.properties.severity} ({al.properties.escalation_tier})<br />
                  <b>Target:</b> {al.properties.station_name || al.properties.station_id}<br />
                  <b>SMS Status:</b> {al.properties.sms_status} (to {al.properties.recipient_name})<br />
                  <b>Dispatched At:</b> {al.properties.triggered_at ? new Date(al.properties.triggered_at).toLocaleTimeString() : 'N/A'}
                </div>
              </Popup>
            </CircleMarker>
          ))}

          <ScaleControl position="bottomleft" />
          <ZoomControl position="topright" />
          <MapLegend />
        </MapContainer>

        {/* Floating Point Inspection Drawer */}
        {inspectResult && (
          <div
            style={{
              position: 'absolute',
              top: '16px',
              right: '16px',
              width: '380px',
              maxHeight: 'calc(100% - 32px)',
              background: '#ffffff',
              borderRadius: '8px',
              boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
              border: '1px solid #e2e8f0',
              zIndex: 1000,
              display: 'flex',
              flexDirection: 'column',
              overflow: 'hidden'
            }}
          >
            <div style={{ padding: '12px 16px', background: '#f8fafc', borderBottom: '1px solid #e2e8f0', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <span style={{ fontSize: '10px', color: '#64748b', fontWeight: 'bold' }}>POINT INSPECTION</span>
                <h4 style={{ margin: '2px 0 0 0', fontSize: '14px', color: '#0f172a' }}>
                  {inspectResult.nearest_station_name}
                </h4>
              </div>
              <button
                onClick={() => setInspectResult(null)}
                style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#64748b' }}
              >
                <MdClose size={18} />
              </button>
            </div>

            <div style={{ padding: '16px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: '8px', fontSize: '12px' }}>
                <div style={{ background: '#f8fafc', padding: '8px', borderRadius: '4px', border: '1px solid #e2e8f0' }}>
                  <span style={{ color: '#64748b', fontSize: '10px' }}>Distance to Station</span>
                  <div style={{ fontWeight: 'bold', color: '#1e293b' }}>{inspectResult.distance_km} km</div>
                </div>
                <div style={{ background: '#f8fafc', padding: '8px', borderRadius: '4px', border: '1px solid #e2e8f0' }}>
                  <span style={{ color: '#64748b', fontSize: '10px' }}>3-Year Risk Tier</span>
                  <div style={{ fontWeight: 'bold', color: getRiskColor(inspectResult.risk_level) }}>
                    {inspectResult.risk_level} ({inspectResult.risk_score_3yr})
                  </div>
                </div>
              </div>

              <div>
                <span style={{ fontSize: '11px', fontWeight: 'bold', color: '#475569' }}>Chronological LULC Trajectory:</span>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '4px', marginTop: '4px' }}>
                  {inspectResult.trajectory?.map((cls, idx) => (
                    <span
                      key={idx}
                      style={{
                        background: '#eff6ff',
                        color: '#1d4ed8',
                        padding: '2px 6px',
                        borderRadius: '4px',
                        fontSize: '11px',
                        border: '1px solid #bfdbfe'
                      }}
                    >
                      {idx > 0 && <span style={{ color: '#94a3b8', marginRight: '4px' }}>➔</span>}
                      {cls}
                    </span>
                  ))}
                </div>
              </div>

              {/* Spectral Curves Chart */}
              <div>
                <span style={{ fontSize: '11px', fontWeight: 'bold', color: '#475569' }}>Multi-Epoch Spectral Indices (NDVI / NDBI / NDWI):</span>
                <div style={{ height: '140px', marginTop: '6px' }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={inspectResult.spectral_profile}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="date" tick={{ fontSize: 9 }} tickFormatter={(d) => d.slice(0, 4)} />
                      <YAxis domain={[-0.5, 1]} tick={{ fontSize: 9 }} />
                      <RechartsTooltip />
                      <Line type="monotone" dataKey="ndvi" stroke="#16a34a" name="NDVI" dot={false} strokeWidth={2} />
                      <Line type="monotone" dataKey="ndbi" stroke="#dc2626" name="NDBI" dot={false} strokeWidth={2} />
                      <Line type="monotone" dataKey="ndwi" stroke="#0284c7" name="NDWI" dot={false} strokeWidth={1.5} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              <div style={{ background: '#f8fafc', padding: '10px', borderRadius: '6px', border: '1px solid #e2e8f0', fontSize: '11px', color: '#475569' }}>
                <div><strong>Verification Verdict:</strong> {inspectResult.verification_verdict} (Score: {inspectResult.persistence_score})</div>
                <div style={{ marginTop: '4px' }}><strong>Local Context:</strong> {inspectResult.nearby_events_count} verified events & {inspectResult.nearby_alerts_count} active alerts within 10 km buffer.</div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Bi-Temporal Comparison Modal */}
      {compareModalOpen && (
        <div
          style={{
            position: 'fixed',
            top: 0, left: 0, right: 0, bottom: 0,
            background: 'rgba(0,0,0,0.5)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            zIndex: 2000
          }}
        >
          <div
            style={{
              background: '#ffffff',
              borderRadius: '8px',
              width: '680px',
              maxWidth: '90vw',
              maxHeight: '90vh',
              overflowY: 'auto',
              boxShadow: '0 10px 25px rgba(0,0,0,0.2)'
            }}
          >
            <div style={{ padding: '16px 20px', borderBottom: '1px solid #e5e7eb', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <h3 style={{ margin: 0, fontSize: '16px', color: '#0f172a', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <MdCompareArrows size={20} color="#1d4ed8" /> Bi-Temporal Side-by-Side Change Analysis
                </h3>
                <p style={{ margin: '2px 0 0 0', fontSize: '12px', color: '#64748b' }}>
                  Quantify cross-epoch land conversion dynamics between two observation baselines.
                </p>
              </div>
              <button
                onClick={() => setCompareModalOpen(false)}
                style={{ background: 'transparent', border: 'none', cursor: 'pointer', color: '#64748b' }}
              >
                <MdClose size={20} />
              </button>
            </div>

            <div style={{ padding: '20px' }}>
              {/* Epoch Selection Row */}
              <div style={{ display: 'flex', gap: '16px', alignItems: 'center', marginBottom: '16px' }}>
                <div style={{ flex: 1 }}>
                  <label style={{ display: 'block', fontSize: '11px', fontWeight: 'bold', color: '#475569', marginBottom: '4px' }}>
                    Baseline Epoch (Year A)
                  </label>
                  <select
                    value={compareYearA}
                    onChange={(e) => setCompareYearA(parseInt(e.target.value))}
                    style={{ width: '100%', padding: '6px 10px', borderRadius: '4px', border: '1px solid #cbd5e1', fontSize: '13px' }}
                  >
                    {[2022, 2023, 2024, 2025, 2026].map((yr) => (
                      <option key={yr} value={yr}>{yr} Observation</option>
                    ))}
                  </select>
                </div>

                <div style={{ fontSize: '20px', color: '#94a3b8', paddingTop: '16px' }}>➔</div>

                <div style={{ flex: 1 }}>
                  <label style={{ display: 'block', fontSize: '11px', fontWeight: 'bold', color: '#475569', marginBottom: '4px' }}>
                    Comparison Epoch (Year B)
                  </label>
                  <select
                    value={compareYearB}
                    onChange={(e) => setCompareYearB(parseInt(e.target.value))}
                    style={{ width: '100%', padding: '6px 10px', borderRadius: '4px', border: '1px solid #cbd5e1', fontSize: '13px' }}
                  >
                    {[2022, 2023, 2024, 2025, 2026].map((yr) => (
                      <option key={yr} value={yr}>{yr} Observation</option>
                    ))}
                  </select>
                </div>

                <div style={{ paddingTop: '16px' }}>
                  <button
                    onClick={handleRunBiTemporal}
                    disabled={compareLoading}
                    style={{
                      background: '#1d4ed8',
                      color: '#ffffff',
                      border: 'none',
                      borderRadius: '4px',
                      padding: '8px 16px',
                      fontSize: '13px',
                      fontWeight: '600',
                      cursor: compareLoading ? 'not-allowed' : 'pointer'
                    }}
                  >
                    {compareLoading ? 'Calculating...' : 'Compare'}
                  </button>
                </div>
              </div>

              {/* Comparison Output */}
              {compareResult && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px' }}>
                    <div style={{ background: '#fef2f2', padding: '12px', borderRadius: '6px', border: '1px solid #fecaca' }}>
                      <span style={{ fontSize: '11px', color: '#dc2626', fontWeight: 'bold' }}>Net Built-Up Expansion</span>
                      <div style={{ fontSize: '20px', fontWeight: 'bold', color: '#dc2626', marginTop: '2px' }}>
                        +{compareResult.net_builtup_gain_pct}%
                      </div>
                    </div>

                    <div style={{ background: '#fffbeb', padding: '12px', borderRadius: '6px', border: '1px solid #fef3c7' }}>
                      <span style={{ fontSize: '11px', color: '#d97706', fontWeight: 'bold' }}>Canopy / Crop Loss</span>
                      <div style={{ fontSize: '20px', fontWeight: 'bold', color: '#d97706', marginTop: '2px' }}>
                        -{compareResult.vegetation_loss_pct}%
                      </div>
                    </div>

                    <div style={{ background: '#f0fdf4', padding: '12px', borderRadius: '6px', border: '1px solid #bbf7d0' }}>
                      <span style={{ fontSize: '11px', color: '#16a34a', fontWeight: 'bold' }}>Units Analyzed</span>
                      <div style={{ fontSize: '20px', fontWeight: 'bold', color: '#16a34a', marginTop: '2px' }}>
                        {compareResult.total_units_analyzed}
                      </div>
                    </div>
                  </div>

                  <div>
                    <h5 style={{ margin: '0 0 8px 0', fontSize: '13px', fontWeight: 'bold', color: '#334155' }}>
                      Top Land Transformation Pathways ({compareYearA} ➔ {compareYearB}):
                    </h5>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                      {compareResult.top_transitions?.map((t, idx) => (
                        <div
                          key={idx}
                          style={{
                            padding: '8px 12px',
                            background: '#f8fafc',
                            borderRadius: '4px',
                            border: '1px solid #e2e8f0',
                            display: 'flex',
                            justifyContent: 'space-between',
                            fontSize: '12px'
                          }}
                        >
                          <span style={{ fontWeight: '600', color: '#1e293b' }}>{t.transition}</span>
                          <span style={{ color: '#64748b' }}>
                            {t.count} units ({t.share_pct}%)
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div style={{ background: '#eff6ff', padding: '12px', borderRadius: '6px', border: '1px solid #bfdbfe' }}>
                    <h5 style={{ margin: '0 0 6px 0', fontSize: '12px', fontWeight: 'bold', color: '#1e40af' }}>
                      Key Corridor Transformation Insights:
                    </h5>
                    <ul style={{ margin: 0, paddingLeft: '18px', fontSize: '12px', color: '#1e3a8a' }}>
                      {compareResult.corridor_insights?.map((ins, i) => (
                        <li key={i} style={{ marginBottom: '3px' }}>{ins}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MapView;
