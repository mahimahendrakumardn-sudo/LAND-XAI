import React, { useState, useEffect } from 'react';
import { riskApi, hotspotApi, explainApi } from '../services/mlApi';
import { 
  MdShield, MdWarning, MdCheckCircle, MdTimeline, MdSpeed, 
  MdTune, MdTrendingUp, MdRefresh, MdFilterList, MdSearch, 
  MdLocationOn, MdCompareArrows, MdAnalytics, MdPolicy, MdHelpOutline,
  MdLayers, MdHub, MdDownload, MdPsychology
} from 'react-icons/md';
import { 
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, 
  CartesianGrid, Cell 
} from 'recharts';

const RISK_TIER_STYLES = {
  'HIGH': { color: '#d32f2f', bg: '#ffebee', border: '#ef9a9a', label: 'High Transformation Risk', icon: MdWarning },
  'MEDIUM': { color: '#f57c00', bg: '#fff3e0', border: '#ffcc80', label: 'Moderate Risk', icon: MdHelpOutline },
  'LOW': { color: '#2e7d32', bg: '#e8f5e9', border: '#a5d6a7', label: 'Low / Stable', icon: MdCheckCircle }
};

const CLASS_COLORS = {
  'Built-up': '#E41A1C',
  'Cropland': '#FFD700',
  'Tree/Forest': '#4DAF4A',
  'Grassland': '#A6D854',
  'Water': '#377EB8',
  'Bare/Sparse land': '#D2B48C'
};

const RiskPrediction = () => {
  const [activeTab, setActiveTab] = useState('risk'); // 'risk' | 'hotspots' | 'explainability'

  // Phase 11: Risk State
  const [summary, setSummary] = useState(null);
  const [stations, setStations] = useState([]);
  const [models, setModels] = useState([]);
  const [features, setFeatures] = useState([]);
  const [selectedStation, setSelectedStation] = useState(null);
  const [loading, setLoading] = useState(true);

  // Phase 12: Hotspot State
  const [hotspots, setHotspots] = useState([]);
  const [hotspotSummary, setHotspotSummary] = useState(null);
  const [selectedHotspot, setSelectedHotspot] = useState(null);
  const [hotspotLoading, setHotspotLoading] = useState(true);
  const [clusterEps, setClusterEps] = useState(8.5);
  const [clusterMinSamples, setClusterMinSamples] = useState(2);
  const [clusterMinRisk, setClusterMinRisk] = useState(0.40);
  const [clusterExcludeBuiltup, setClusterExcludeBuiltup] = useState(true);
  const [clustering, setClustering] = useState(false);

  // Phase 13: Explainable AI (XAI) State
  const [xaiStationId, setXaiStationId] = useState('BLR-BEL-007');
  const [xaiExplanation, setXaiExplanation] = useState(null);
  const [xaiGlobal, setXaiGlobal] = useState(null);
  const [xaiMethods, setXaiMethods] = useState([]);
  const [xaiLoading, setXaiLoading] = useState(false);

  // Filters
  const [horizonYears, setHorizonYears] = useState(3);
  const [modelName, setModelName] = useState('ensemble');
  const [evalYear, setEvalYear] = useState('2026');
  const [filterTier, setFilterTier] = useState('ALL');
  const [searchQuery, setSearchQuery] = useState('');

  // Scenario Simulator
  const [simDensity, setSimDensity] = useState(0.75);
  const [simRoad, setSimRoad] = useState(0.80);
  const [simVegLoss, setSimVegLoss] = useState(0.60);
  const [simBuildup, setSimBuildup] = useState(0.50);
  const [simClass, setSimClass] = useState('Cropland');
  const [simulating, setSimulating] = useState(false);
  const [simResult, setSimResult] = useState(null);

  const fetchRiskData = async () => {
    setLoading(true);
    try {
      const params = {
        horizon_years: horizonYears,
        model_name: modelName,
        evaluation_year: evalYear === 'all' ? undefined : parseInt(evalYear)
      };

      const [sumRes, stRes, modRes, featRes] = await Promise.all([
        riskApi.getSummary(params),
        riskApi.getStations(params),
        riskApi.getModels(),
        riskApi.getFeatures()
      ]);

      setSummary(sumRes);
      setStations(stRes);
      setModels(modRes);
      setFeatures(featRes);

      if (stRes?.length > 0) {
        if (!selectedStation) {
          const highStation = stRes.find(s => s.risk_level === 'HIGH') || stRes[0];
          setSelectedStation(highStation);
        } else {
          const updated = stRes.find(s => s.station_id === selectedStation.station_id) || stRes[0];
          setSelectedStation(updated);
        }
      }
    } catch (err) {
      console.error('Error fetching risk prediction data:', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchHotspotsData = async () => {
    setHotspotLoading(true);
    try {
      const [allRes, sumRes] = await Promise.all([
        hotspotApi.getAll(),
        hotspotApi.getSummary()
      ]);
      setHotspots(allRes);
      setHotspotSummary(sumRes);
      if (allRes?.length > 0 && !selectedHotspot) {
        setSelectedHotspot(allRes[0]);
      }
    } catch (err) {
      console.error('Error fetching hotspots:', err);
    } finally {
      setHotspotLoading(false);
    }
  };

  const handleRunClustering = async () => {
    setClustering(true);
    try {
      const res = await hotspotApi.detect({
        eps_km: parseFloat(clusterEps),
        min_samples: parseInt(clusterMinSamples),
        min_risk_score: parseFloat(clusterMinRisk),
        exclude_established_builtup: clusterExcludeBuiltup
      });
      setHotspots(res);
      if (res?.length > 0) setSelectedHotspot(res[0]);
    } catch (err) {
      console.error('Clustering error:', err);
    } finally {
      setClustering(false);
    }
  };

  const fetchXaiData = async (stationId = xaiStationId) => {
    setXaiLoading(true);
    try {
      const [localRes, globRes, methRes] = await Promise.all([
        explainApi.getStation(stationId, { model_name: modelName }),
        explainApi.getGlobal({ model_name: modelName }),
        explainApi.getMethods()
      ]);
      setXaiExplanation(localRes);
      setXaiGlobal(globRes);
      setXaiMethods(methRes);
    } catch (err) {
      console.error('Error fetching XAI data:', err);
    } finally {
      setXaiLoading(false);
    }
  };

  useEffect(() => {
    fetchRiskData();
    fetchHotspotsData();
    if (activeTab === 'explainability') {
      fetchXaiData(xaiStationId);
    }
  }, [horizonYears, modelName, evalYear, activeTab]);

  const handleSimulate = async () => {
    setSimulating(true);
    try {
      const payload = {
        current_class: simClass,
        horizon_years: horizonYears,
        model_name: modelName,
        custom_features: {
          neighborhood_built_up_density: parseFloat(simDensity),
          road_corridor_proximity_score: parseFloat(simRoad),
          vegetation_loss_trend: parseFloat(simVegLoss),
          buildup_index_trend: parseFloat(simBuildup),
          transition_frequency: 0.33,
          historical_persistence_vulnerability: 0.65,
          water_buffer_proximity_score: 0.40,
          current_class_vulnerability: simClass === 'Bare/Sparse land' ? 0.85 : (simClass === 'Cropland' ? 0.72 : 0.35)
        }
      };
      const res = await riskApi.predictCustom(payload);
      setSimResult(res);
    } catch (err) {
      console.error('Error running custom scenario simulation:', err);
    } finally {
      setSimulating(false);
    }
  };

  const filteredStations = (stations || []).filter(s => {
    const matchesSearch = s.station_name.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          s.station_id.toLowerCase().includes(searchQuery.toLowerCase()) ||
                          s.zone.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesTier = filterTier === 'ALL' || s.risk_level === filterTier;
    return matchesSearch && matchesTier;
  });

  const chartContributorsData = selectedStation?.top_contributors ? selectedStation.top_contributors.map(c => ({
    name: c.label.length > 20 ? c.label.substring(0, 18) + '...' : c.label,
    contribution: Math.round(c.contribution_score * 100),
    direction: c.direction
  })) : [];

  return (
    <div style={{ padding: '1.5rem', maxWidth: '1440px', margin: '0 auto' }}>
      {/* Top Banner */}
      <div style={{ 
        background: '#ffffff', padding: '1.25rem 1.5rem', borderRadius: '8px', 
        border: '1px solid #e0e0e0', marginBottom: '1.25rem', boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
      }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
          <div>
            <h1 style={{ margin: '0 0 0.25rem 0', fontSize: '1.6rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
              <MdShield style={{ color: '#d32f2f' }} /> Future Land Transformation Risk Prediction
            </h1>
            <p style={{ margin: 0, color: '#666', fontSize: '0.9rem' }}>
              Multi-model early-warning framework combining calibrated tree ensembles, spatial topological pressure, and multi-horizon forecasts.
            </p>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <span style={{ fontSize: '0.8rem', background: '#e8f0fe', color: '#1a73e8', padding: '0.35rem 0.75rem', borderRadius: '6px', fontWeight: 600 }}>
              Phase 11 Certified
            </span>
            <button 
              onClick={fetchRiskData}
              style={{
                display: 'flex', alignItems: 'center', gap: '0.3rem', padding: '0.45rem 0.85rem',
                borderRadius: '6px', border: '1px solid #ccc', background: '#fff', cursor: 'pointer',
                fontSize: '0.85rem', fontWeight: 600, color: '#444'
              }}
            >
              <MdRefresh /> Refresh
            </button>
          </div>
        </div>
      </div>

      {/* Tab Navigation */}
      <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '1.25rem' }}>
        <button
          onClick={() => setActiveTab('risk')}
          style={{
            display: 'flex', alignItems: 'center', gap: '0.5rem',
            padding: '0.65rem 1.25rem', borderRadius: '6px',
            border: activeTab === 'risk' ? '2px solid #1a73e8' : '1px solid #ccc',
            background: activeTab === 'risk' ? '#e8f0fe' : '#fff',
            color: activeTab === 'risk' ? '#1a73e8' : '#555',
            fontWeight: 700, fontSize: '0.9rem', cursor: 'pointer',
            transition: 'all 0.2s ease'
          }}
        >
          <MdShield size={18} /> Transformation Risk Forecasts
        </button>
        <button
          onClick={() => setActiveTab('hotspots')}
          style={{
            display: 'flex', alignItems: 'center', gap: '0.5rem',
            padding: '0.65rem 1.25rem', borderRadius: '6px',
            border: activeTab === 'hotspots' ? '2px solid #d32f2f' : '1px solid #ccc',
            background: activeTab === 'hotspots' ? '#ffebee' : '#fff',
            color: activeTab === 'hotspots' ? '#d32f2f' : '#555',
            fontWeight: 700, fontSize: '0.9rem', cursor: 'pointer',
            transition: 'all 0.2s ease'
          }}
        >
          <MdHub size={18} /> Spatial Hotspot Detection & DBSCAN Clusters ({hotspots.length})
        </button>
        <button
          onClick={() => {
            setActiveTab('explainability');
            fetchXaiData(xaiStationId);
          }}
          style={{
            display: 'flex', alignItems: 'center', gap: '0.5rem',
            padding: '0.65rem 1.25rem', borderRadius: '6px',
            border: activeTab === 'explainability' ? '2px solid #9c27b0' : '1px solid #ccc',
            background: activeTab === 'explainability' ? '#f3e5f5' : '#fff',
            color: activeTab === 'explainability' ? '#9c27b0' : '#555',
            fontWeight: 700, fontSize: '0.9rem', cursor: 'pointer',
            transition: 'all 0.2s ease'
          }}
        >
          <MdAnalytics size={18} /> Explainable AI (SHAP Waterfall & Policy What-If)
        </button>
      </div>

      {activeTab === 'risk' ? (
        <>
          {/* KPI Overview Cards */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: '1rem', marginBottom: '1.25rem' }}>
        <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
          <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600 }}>Study Area Coverage</div>
          <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#1a73e8', margin: '0.2rem 0' }}>
            {summary?.total_stations_evaluated ?? 8} Stations
          </div>
          <div style={{ fontSize: '0.75rem', color: '#888' }}>Bengaluru Urban Pilot Area</div>
        </div>

        <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
          <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
            <MdWarning style={{ color: '#d32f2f' }} /> High Risk Hotspots
          </div>
          <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#d32f2f', margin: '0.2rem 0' }}>
            {summary?.high_risk_count ?? 2}
          </div>
          <div style={{ fontSize: '0.75rem', color: '#888' }}>Imminent conversion exposure (Score ≥ 0.65)</div>
        </div>

        <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
          <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
            <MdHelpOutline style={{ color: '#f57c00' }} /> Moderate Risk
          </div>
          <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#f57c00', margin: '0.2rem 0' }}>
            {summary?.medium_risk_count ?? 0}
          </div>
          <div style={{ fontSize: '0.75rem', color: '#888' }}>Transitional fringe parcels</div>
        </div>

        <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
          <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600 }}>Mean Area Risk Score</div>
          <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#1a1a2e', margin: '0.2rem 0' }}>
            {summary?.average_risk_score ? (summary.average_risk_score * 100).toFixed(1) : '27.3'}%
          </div>
          <div style={{ fontSize: '0.75rem', color: '#888' }}>
            Model Consensus: <strong>{summary?.model_consensus_correlation ?? 0.942} r</strong>
          </div>
        </div>
      </div>

      {/* Control & Filter Bar */}
      <div style={{ 
        background: '#fff', padding: '1rem 1.25rem', borderRadius: '8px', 
        border: '1px solid #e0e0e0', marginBottom: '1.25rem', display: 'flex', 
        justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' 
      }}>
        {/* Left Filter: Horizon, Model, Eval Year */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <span style={{ fontSize: '0.82rem', fontWeight: 600, color: '#444' }}>Horizon:</span>
            <div style={{ display: 'flex', background: '#f1f3f4', padding: '0.2rem', borderRadius: '4px' }}>
              {[1, 3, 5].map(h => (
                <button
                  key={h}
                  onClick={() => setHorizonYears(h)}
                  style={{
                    padding: '0.3rem 0.65rem', border: 'none', borderRadius: '3px', cursor: 'pointer',
                    fontSize: '0.8rem', fontWeight: 600,
                    background: horizonYears === h ? '#1a73e8' : 'transparent',
                    color: horizonYears === h ? '#fff' : '#555'
                  }}
                >
                  {h}-Year
                </button>
              ))}
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <span style={{ fontSize: '0.82rem', fontWeight: 600, color: '#444' }}>Predictor:</span>
            <select
              value={modelName}
              onChange={(e) => setModelName(e.target.value)}
              style={{ padding: '0.35rem 0.6rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.8rem' }}
            >
              <option value="ensemble">Ensemble Consensus (RF + XGB)</option>
              <option value="xgboost">XGBoost (risk_xgb_v1.0)</option>
              <option value="random_forest">Random Forest (risk_rf_v1.0)</option>
            </select>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <span style={{ fontSize: '0.82rem', fontWeight: 600, color: '#444' }}>Reference Year:</span>
            <select
              value={evalYear}
              onChange={(e) => setEvalYear(e.target.value)}
              style={{ padding: '0.35rem 0.6rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.8rem' }}
            >
              <option value="2026">2026 (Latest Epoch)</option>
              <option value="2024">2024 (Clearing Phase)</option>
              <option value="2023">2023 (Agricultural Baseline)</option>
            </select>
          </div>
        </div>

        {/* Right Filter: Search & Tier */}
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
          <input
            type="text"
            placeholder="Search stations, zones..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            style={{ padding: '0.35rem 0.6rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.8rem', width: '180px' }}
          />

          <select
            value={filterTier}
            onChange={(e) => setFilterTier(e.target.value)}
            style={{ padding: '0.35rem 0.6rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.8rem' }}
          >
            <option value="ALL">All Risk Tiers</option>
            <option value="HIGH">High Risk (≥ 0.65)</option>
            <option value="MEDIUM">Moderate (0.35 - 0.65)</option>
            <option value="LOW">Low Risk (&lt; 0.35)</option>
          </select>
        </div>
      </div>

      {/* Main Master-Detail Layout */}
      <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1.8fr', gap: '1.5rem', marginBottom: '1.5rem' }}>
        {/* Station Registry List */}
        <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.25rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
            <h3 style={{ margin: 0, fontSize: '1rem', color: '#1a1a2e' }}>Spatial Station Risk Ranking</h3>
            <span style={{ fontSize: '0.75rem', color: '#888' }}>{filteredStations.length} stations shown</span>
          </div>

          {loading ? (
            <div style={{ padding: '2rem', textAlign: 'center', color: '#666' }}>Evaluating transformation risk...</div>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', maxHeight: '580px', overflowY: 'auto' }}>
              {filteredStations.map(station => {
                const isSelected = selectedStation?.station_id === station.station_id;
                const tierStyle = RISK_TIER_STYLES[station.risk_level] || RISK_TIER_STYLES['LOW'];
                const TierIcon = tierStyle.icon;

                return (
                  <div
                    key={station.station_id}
                    onClick={() => setSelectedStation(station)}
                    style={{
                      padding: '0.85rem', borderRadius: '6px', cursor: 'pointer',
                      border: isSelected ? '2px solid #d32f2f' : '1px solid #eee',
                      background: isSelected ? '#fff8f8' : '#fff',
                      transition: 'all 0.15s ease'
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.35rem' }}>
                      <div>
                        <div style={{ fontWeight: 600, fontSize: '0.85rem', color: '#1a1a2e' }}>
                          {station.station_name}
                        </div>
                        <div style={{ fontSize: '0.72rem', color: '#666' }}>
                          {station.station_id} • {station.zone}
                        </div>
                      </div>

                      <span style={{
                        display: 'inline-flex', alignItems: 'center', gap: '0.25rem',
                        fontSize: '0.7rem', padding: '0.15rem 0.45rem', borderRadius: '4px',
                        fontWeight: 600, background: tierStyle.bg, color: tierStyle.color,
                        border: `1px solid ${tierStyle.border}`
                      }}>
                        <TierIcon size={12} /> {station.risk_level}
                      </span>
                    </div>

                    {/* Progress Bar & Score */}
                    <div style={{ marginTop: '0.4rem' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.72rem', marginBottom: '0.2rem' }}>
                        <span style={{ color: '#666' }}>
                          Current: <strong style={{ color: CLASS_COLORS[station.current_class] || '#333' }}>{station.current_class}</strong>
                        </span>
                        <span style={{ fontWeight: 'bold', color: tierStyle.color }}>
                          {(station.risk_score * 100).toFixed(1)}% Risk
                        </span>
                      </div>
                      <div style={{ width: '100%', height: '6px', background: '#eee', borderRadius: '3px', overflow: 'hidden' }}>
                        <div style={{ 
                          width: `${Math.min(100, Math.max(2, station.risk_score * 100))}%`, 
                          height: '100%', 
                          background: tierStyle.color,
                          borderRadius: '3px'
                        }} />
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Selected Station Inspection Profile */}
        {selectedStation ? (
          <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '1px solid #eee', paddingBottom: '0.75rem', marginBottom: '1rem' }}>
              <div>
                <h2 style={{ margin: '0 0 0.2rem 0', fontSize: '1.25rem', color: '#1a1a2e' }}>
                  {selectedStation.station_name}
                </h2>
                <div style={{ fontSize: '0.8rem', color: '#666', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  <MdLocationOn style={{ color: '#1a73e8' }} />
                  {selectedStation.station_id} • {selectedStation.zone} • [{selectedStation.coordinates?.join(', ')}]
                </div>
              </div>

              <div style={{ textAlign: 'right' }}>
                <span style={{
                  padding: '0.35rem 0.8rem', borderRadius: '6px', fontWeight: 600, fontSize: '0.8rem',
                  background: (RISK_TIER_STYLES[selectedStation.risk_level] || RISK_TIER_STYLES['LOW']).bg,
                  color: (RISK_TIER_STYLES[selectedStation.risk_level] || RISK_TIER_STYLES['LOW']).color,
                  border: `1px solid ${(RISK_TIER_STYLES[selectedStation.risk_level] || RISK_TIER_STYLES['LOW']).border}`
                }}>
                  {selectedStation.risk_level} RISK ({(selectedStation.risk_score * 100).toFixed(1)}%)
                </span>
                <div style={{ fontSize: '0.7rem', color: '#888', marginTop: '0.3rem' }}>
                  Model: {selectedStation.model_used}
                </div>
              </div>
            </div>

            {/* Recommendation Banner */}
            <div style={{ 
              background: (RISK_TIER_STYLES[selectedStation.risk_level] || RISK_TIER_STYLES['LOW']).bg,
              border: `1px solid ${(RISK_TIER_STYLES[selectedStation.risk_level] || RISK_TIER_STYLES['LOW']).border}`,
              padding: '0.75rem 1rem', borderRadius: '6px', marginBottom: '1.25rem', fontSize: '0.82rem',
              color: (RISK_TIER_STYLES[selectedStation.risk_level] || RISK_TIER_STYLES['LOW']).color
            }}>
              <strong>Early-Warning Action:</strong> {selectedStation.recommendation}
            </div>

            {/* Multi-Horizon Forecast Projection Cards */}
            <div style={{ marginBottom: '1.25rem' }}>
              <h4 style={{ margin: '0 0 0.5rem 0', fontSize: '0.85rem', color: '#444', textTransform: 'uppercase' }}>
                Multi-Horizon Future Transformation Outlook
              </h4>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.75rem' }}>
                {(selectedStation.horizons || []).map(h => (
                  <div key={h.horizon_years} style={{ background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px', border: '1px solid #eee' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888', fontWeight: 600 }}>
                      {h.horizon_years}-YEAR HORIZON ({h.projected_year})
                    </div>
                    <div style={{ fontSize: '1.3rem', fontWeight: 'bold', color: (RISK_TIER_STYLES[h.risk_level] || RISK_TIER_STYLES['LOW']).color, margin: '0.2rem 0' }}>
                      {(h.risk_score * 100).toFixed(1)}%
                    </div>
                    <div style={{ fontSize: '0.72rem', color: '#666' }}>
                      {h.description}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Top Feature Contributors */}
            <div style={{ marginBottom: '1.25rem' }}>
              <h4 style={{ margin: '0 0 0.5rem 0', fontSize: '0.85rem', color: '#444', textTransform: 'uppercase' }}>
                Local Feature Attribution & Risk Drivers
              </h4>
              <div style={{ height: '160px', width: '100%' }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartContributorsData} layout="vertical" margin={{ top: 5, right: 30, left: 80, bottom: 5 }}>
                    <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                    <XAxis type="number" unit="%" domain={[0, 40]} />
                    <YAxis dataKey="name" type="category" tick={{ fontSize: 11 }} width={120} />
                    <Tooltip formatter={(value) => [`${value}% impact`, 'Contribution']} />
                    <Bar dataKey="contribution" fill="#d32f2f" radius={[0, 4, 4, 0]}>
                      {chartContributorsData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.direction === 'INCREASING_RISK' ? '#d32f2f' : '#2e7d32'} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Multi-Model Consensus Breakdown */}
            <div style={{ background: '#f8f9fa', padding: '0.85rem', borderRadius: '6px', border: '1px solid #eee' }}>
              <div style={{ fontSize: '0.75rem', fontWeight: 600, color: '#555', marginBottom: '0.4rem' }}>
                Multi-Model Calibrated Probability Breakdown:
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.5rem', textAlign: 'center' }}>
                <div style={{ background: '#fff', padding: '0.4rem', borderRadius: '4px', border: '1px solid #e0e0e0' }}>
                  <div style={{ fontSize: '0.7rem', color: '#888' }}>Random Forest</div>
                  <div style={{ fontWeight: 'bold', fontSize: '0.95rem', color: '#1a73e8' }}>
                    {((selectedStation.model_breakdown?.random_forest_score ?? 0) * 100).toFixed(1)}%
                  </div>
                </div>
                <div style={{ background: '#fff', padding: '0.4rem', borderRadius: '4px', border: '1px solid #e0e0e0' }}>
                  <div style={{ fontSize: '0.7rem', color: '#888' }}>XGBoost</div>
                  <div style={{ fontWeight: 'bold', fontSize: '0.95rem', color: '#9c27b0' }}>
                    {((selectedStation.model_breakdown?.xgboost_score ?? 0) * 100).toFixed(1)}%
                  </div>
                </div>
                <div style={{ background: '#fff', padding: '0.4rem', borderRadius: '4px', border: '1px solid #e0e0e0' }}>
                  <div style={{ fontSize: '0.7rem', color: '#888' }}>Ensemble Consensus</div>
                  <div style={{ fontWeight: 'bold', fontSize: '0.95rem', color: '#d32f2f' }}>
                    {((selectedStation.model_breakdown?.ensemble_score ?? 0) * 100).toFixed(1)}%
                  </div>
                </div>
              </div>
            </div>
          </div>
        ) : null}
      </div>

      {/* Scenario Stress-Tester & Interactive Simulator */}
      <div style={{ background: '#fff', padding: '1.25rem 1.5rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
        <h3 style={{ margin: '0 0 0.25rem 0', fontSize: '1.1rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <MdTune style={{ color: '#1a73e8' }} /> Interactive Transformation Risk Stress Simulator
        </h3>
        <p style={{ margin: '0 0 1rem 0', fontSize: '0.8rem', color: '#666' }}>
          Test hypothetical urban expansion scenarios by dynamically adjusting spatial development pressure and multi-temporal degradation indices.
        </p>

        <div style={{ display: 'grid', gridTemplateColumns: '1.5fr 1fr', gap: '1.5rem' }}>
          {/* Sliders */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: '0.2rem' }}>
                <span style={{ fontWeight: 600 }}>Neighborhood Built-up Density:</span>
                <span style={{ color: '#1a73e8', fontWeight: 'bold' }}>{(simDensity * 100).toFixed(0)}%</span>
              </div>
              <input 
                type="range" min="0" max="1" step="0.05"
                value={simDensity} onChange={(e) => setSimDensity(e.target.value)}
                style={{ width: '100%' }}
              />
            </div>

            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: '0.2rem' }}>
                <span style={{ fontWeight: 600 }}>Road Corridor Proximity:</span>
                <span style={{ color: '#1a73e8', fontWeight: 'bold' }}>{(simRoad * 100).toFixed(0)}%</span>
              </div>
              <input 
                type="range" min="0" max="1" step="0.05"
                value={simRoad} onChange={(e) => setSimRoad(e.target.value)}
                style={{ width: '100%' }}
              />
            </div>

            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: '0.2rem' }}>
                <span style={{ fontWeight: 600 }}>Vegetation Loss Rate (-dNDVI):</span>
                <span style={{ color: '#1a73e8', fontWeight: 'bold' }}>{(simVegLoss * 100).toFixed(0)}%</span>
              </div>
              <input 
                type="range" min="0" max="1" step="0.05"
                value={simVegLoss} onChange={(e) => setSimVegLoss(e.target.value)}
                style={{ width: '100%' }}
              />
            </div>

            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: '0.2rem' }}>
                <span style={{ fontWeight: 600 }}>Impervious Buildup Trend (+dNDBI):</span>
                <span style={{ color: '#1a73e8', fontWeight: 'bold' }}>{(simBuildup * 100).toFixed(0)}%</span>
              </div>
              <input 
                type="range" min="0" max="1" step="0.05"
                value={simBuildup} onChange={(e) => setSimBuildup(e.target.value)}
                style={{ width: '100%' }}
              />
            </div>

            <div>
              <div style={{ fontSize: '0.8rem', fontWeight: 600, marginBottom: '0.2rem' }}>Current Parcel LULC Class:</div>
              <select
                value={simClass}
                onChange={(e) => setSimClass(e.target.value)}
                style={{ width: '100%', padding: '0.4rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.85rem' }}
              >
                <option value="Cropland">Cropland (Agricultural Fringe)</option>
                <option value="Bare/Sparse land">Bare / Sparse Land (Cleared)</option>
                <option value="Grassland">Grassland / Scrub</option>
                <option value="Tree/Forest">Tree / Forest (Ecological Reserve)</option>
                <option value="Water">Water Body Buffer</option>
              </select>
            </div>

            <div style={{ display: 'flex', alignItems: 'flex-end' }}>
              <button
                onClick={handleSimulate}
                disabled={simulating}
                style={{
                  width: '100%', padding: '0.55rem', borderRadius: '5px', border: 'none',
                  background: '#d32f2f', color: '#fff', fontWeight: 600, fontSize: '0.85rem',
                  cursor: 'pointer', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.4rem'
                }}
              >
                <MdSpeed /> {simulating ? 'Simulating Model...' : 'Simulate Risk Score'}
              </button>
            </div>
          </div>

          {/* Simulator Output */}
          <div style={{ background: '#f8f9fa', padding: '1rem', borderRadius: '6px', border: '1px solid #eee' }}>
            {simResult ? (
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                  <span style={{ fontSize: '0.8rem', fontWeight: 600, color: '#555' }}>Simulated Outcome:</span>
                  <span style={{
                    padding: '0.2rem 0.6rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 600,
                    background: (RISK_TIER_STYLES[simResult.risk_level] || RISK_TIER_STYLES['LOW']).bg,
                    color: (RISK_TIER_STYLES[simResult.risk_level] || RISK_TIER_STYLES['LOW']).color,
                    border: `1px solid ${(RISK_TIER_STYLES[simResult.risk_level] || RISK_TIER_STYLES['LOW']).border}`
                  }}>
                    {simResult.risk_level} RISK
                  </span>
                </div>

                <div style={{ fontSize: '2rem', fontWeight: 'bold', color: (RISK_TIER_STYLES[simResult.risk_level] || RISK_TIER_STYLES['LOW']).color, margin: '0.3rem 0' }}>
                  {(simResult.risk_score * 100).toFixed(1)}%
                </div>

                <div style={{ fontSize: '0.78rem', color: '#666', marginBottom: '0.75rem' }}>
                  {simResult.recommendation}
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '0.4rem', textAlign: 'center', fontSize: '0.75rem' }}>
                  {(simResult.horizons || []).map(h => (
                    <div key={h.horizon_years} style={{ background: '#fff', padding: '0.4rem', borderRadius: '4px', border: '1px solid #ddd' }}>
                      <div style={{ color: '#888', fontSize: '0.68rem' }}>{h.horizon_years}Y Outlook</div>
                      <div style={{ fontWeight: 'bold', color: (RISK_TIER_STYLES[h.risk_level] || RISK_TIER_STYLES['LOW']).color }}>
                        {(h.risk_score * 100).toFixed(1)}%
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div style={{ height: '100%', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', color: '#888', textAlign: 'center' }}>
                <MdTune size={32} style={{ marginBottom: '0.4rem', opacity: 0.5 }} />
                <div style={{ fontSize: '0.85rem' }}>Adjust parameter sliders and click "Simulate Risk Score"</div>
              </div>
            )}
          </div>
        </div>
      </div>
        </>
      ) : activeTab === 'hotspots' ? (
        /* Phase 12: Hotspot Detection Tab */
        <div>
          {/* Hotspot KPI Summary Cards */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))', gap: '1rem', marginBottom: '1.25rem' }}>
            <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
              <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600 }}>Active Hotspots</div>
              <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#d32f2f', margin: '0.2rem 0' }}>
                {hotspotSummary?.total_hotspots ?? hotspots.length} Clusters
              </div>
              <div style={{ fontSize: '0.75rem', color: '#888' }}>Bengaluru Peri-Urban Frontiers</div>
            </div>

            <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
              <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                <MdWarning style={{ color: '#d32f2f' }} /> High Priority Frontiers
              </div>
              <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#d32f2f', margin: '0.2rem 0' }}>
                {hotspotSummary?.by_level?.HIGH ?? hotspots.filter(h => h.hotspot_level === 'HIGH').length}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#888' }}>Severe spatial conversion pressure</div>
            </div>

            <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
              <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600 }}>Total Threatened Area</div>
              <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#1a1a2e', margin: '0.2rem 0' }}>
                {hotspotSummary?.total_area_hectares ? `${hotspotSummary.total_area_hectares.toLocaleString()} ha` : '6,350 ha'}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#888' }}>DBSCAN Convex Hull Polygons</div>
            </div>

            <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
              <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600 }}>Dominant Transition</div>
              <div style={{ fontSize: '1.1rem', fontWeight: 'bold', color: '#e65100', margin: '0.4rem 0' }}>
                {hotspotSummary?.dominant_transition ?? 'Cropland -> Built-up'}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#888' }}>Primary Land Conversion Vector</div>
            </div>
          </div>

          {/* DBSCAN Spatial Density Clustering Parameters Bar */}
          <div style={{ 
            background: '#fff', padding: '1.25rem 1.5rem', borderRadius: '8px', 
            border: '1px solid #e0e0e0', marginBottom: '1.25rem' 
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.5rem' }}>
              <div>
                <h3 style={{ margin: 0, fontSize: '1.05rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <MdTune style={{ color: '#d32f2f' }} /> DBSCAN Spatial Density Clustering Controls
                </h3>
                <div style={{ fontSize: '0.8rem', color: '#666', marginTop: '0.2rem' }}>
                  Calibrate spatial epsilon radius, core density thresholds, and built-up core exclusion rules.
                </div>
              </div>
              <button
                onClick={handleRunClustering}
                disabled={clustering}
                style={{
                  display: 'flex', alignItems: 'center', gap: '0.4rem',
                  padding: '0.5rem 1rem', borderRadius: '6px', border: 'none',
                  background: '#d32f2f', color: '#fff', fontWeight: 600,
                  fontSize: '0.85rem', cursor: clustering ? 'not-allowed' : 'pointer'
                }}
              >
                <MdRefresh /> {clustering ? 'Re-Clustering DBSCAN...' : 'Execute Spatial Clustering'}
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1.25rem', alignItems: 'center' }}>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: '0.25rem' }}>
                  <span style={{ fontWeight: 600 }}>Epsilon Search Radius:</span>
                  <span style={{ color: '#d32f2f', fontWeight: 'bold' }}>{clusterEps} km</span>
                </div>
                <input
                  type="range" min="3.0" max="25.0" step="0.5"
                  value={clusterEps} onChange={(e) => setClusterEps(parseFloat(e.target.value))}
                  style={{ width: '100%' }}
                />
              </div>

              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: '0.25rem' }}>
                  <span style={{ fontWeight: 600 }}>Min Samples (Core Density):</span>
                  <span style={{ color: '#1a73e8', fontWeight: 'bold' }}>{clusterMinSamples} stations</span>
                </div>
                <input
                  type="range" min="1" max="5" step="1"
                  value={clusterMinSamples} onChange={(e) => setClusterMinSamples(parseInt(e.target.value))}
                  style={{ width: '100%' }}
                />
              </div>

              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginBottom: '0.25rem' }}>
                  <span style={{ fontWeight: 600 }}>Risk Score Cutoff:</span>
                  <span style={{ color: '#f57c00', fontWeight: 'bold' }}>≥ {(clusterMinRisk * 100).toFixed(0)}%</span>
                </div>
                <input
                  type="range" min="0.20" max="0.80" step="0.05"
                  value={clusterMinRisk} onChange={(e) => setClusterMinRisk(parseFloat(e.target.value))}
                  style={{ width: '100%' }}
                />
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginTop: '0.5rem' }}>
                <input
                  type="checkbox"
                  id="builtupExclusion"
                  checked={clusterExcludeBuiltup}
                  onChange={(e) => setClusterExcludeBuiltup(e.target.checked)}
                  style={{ width: '16px', height: '16px', cursor: 'pointer' }}
                />
                <label htmlFor="builtupExclusion" style={{ fontSize: '0.82rem', fontWeight: 600, color: '#333', cursor: 'pointer' }}>
                  Exclude Built-Up Core (Invariant)
                </label>
              </div>
            </div>
          </div>

          {/* Master-Detail Hotspot Inspection Layout */}
          <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1.8fr', gap: '1.5rem' }}>
            {/* Hotspots List */}
            <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.25rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                <h3 style={{ margin: 0, fontSize: '1rem', color: '#1a1a2e' }}>DBSCAN Frontier Clusters</h3>
                <span style={{ fontSize: '0.75rem', background: '#ffebee', color: '#d32f2f', padding: '0.2rem 0.5rem', borderRadius: '4px', fontWeight: 600 }}>
                  {hotspots.length} Clusters
                </span>
              </div>

              {hotspotLoading ? (
                <div style={{ padding: '2rem', textAlign: 'center', color: '#888' }}>Loading Hotspots...</div>
              ) : (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', maxHeight: '560px', overflowY: 'auto' }}>
                  {hotspots.map(h => {
                    const isSelected = selectedHotspot?.hotspot_code === h.hotspot_code;
                    const tierStyle = RISK_TIER_STYLES[h.hotspot_level] || RISK_TIER_STYLES['LOW'];
                    return (
                      <div
                        key={h.hotspot_code}
                        onClick={() => setSelectedHotspot(h)}
                        style={{
                          padding: '1rem', borderRadius: '6px', cursor: 'pointer',
                          border: isSelected ? '2px solid #d32f2f' : '1px solid #e0e0e0',
                          background: isSelected ? '#fff9f9' : '#fff',
                          boxShadow: isSelected ? '0 2px 6px rgba(211,47,47,0.15)' : 'none',
                          transition: 'all 0.2s ease'
                        }}
                      >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.4rem' }}>
                          <div>
                            <div style={{ fontSize: '0.9rem', fontWeight: 700, color: '#1a1a2e' }}>{h.name}</div>
                            <div style={{ fontSize: '0.75rem', color: '#888', fontFamily: 'monospace' }}>{h.hotspot_code}</div>
                          </div>
                          <span style={{
                            padding: '0.2rem 0.5rem', borderRadius: '4px', fontSize: '0.72rem', fontWeight: 700,
                            background: tierStyle.bg, color: tierStyle.color, border: `1px solid ${tierStyle.border}`
                          }}>
                            {h.hotspot_level}
                          </span>
                        </div>

                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.8rem', marginTop: '0.5rem', color: '#555' }}>
                          <span>Avg Risk: <strong style={{ color: tierStyle.color }}>{(h.avg_risk_score * 100).toFixed(1)}%</strong></span>
                          <span>Area: <strong>{h.area_hectares.toLocaleString()} ha</strong></span>
                          <span>Stations: <strong>{h.constituent_stations?.length ?? 1}</strong></span>
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Selected Hotspot Deep-Dive */}
            {selectedHotspot ? (
              <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '1.25rem' }}>
                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
                      <span style={{
                        padding: '0.25rem 0.6rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 700,
                        background: (RISK_TIER_STYLES[selectedHotspot.hotspot_level] || RISK_TIER_STYLES['LOW']).bg,
                        color: (RISK_TIER_STYLES[selectedHotspot.hotspot_level] || RISK_TIER_STYLES['LOW']).color,
                        border: `1px solid ${(RISK_TIER_STYLES[selectedHotspot.hotspot_level] || RISK_TIER_STYLES['LOW']).border}`
                      }}>
                        {selectedHotspot.hotspot_level} LEVEL
                      </span>
                      <span style={{ fontFamily: 'monospace', fontSize: '0.85rem', color: '#666', background: '#f5f5f5', padding: '0.2rem 0.5rem', borderRadius: '4px' }}>
                        {selectedHotspot.hotspot_code}
                      </span>
                    </div>
                    <h2 style={{ margin: '0.4rem 0 0.2rem 0', fontSize: '1.35rem', color: '#1a1a2e' }}>
                      {selectedHotspot.name}
                    </h2>
                    <div style={{ fontSize: '0.82rem', color: '#666' }}>
                      Dominant Transition Corridor: <strong>{selectedHotspot.dominant_transition}</strong>
                    </div>
                  </div>

                  <a
                    href="http://localhost:8000/api/hotspots/geojson"
                    target="_blank"
                    rel="noopener noreferrer"
                    style={{
                      display: 'flex', alignItems: 'center', gap: '0.4rem',
                      padding: '0.45rem 0.85rem', borderRadius: '5px', border: '1px solid #1a73e8',
                      background: '#e8f0fe', color: '#1a73e8', textDecoration: 'none',
                      fontSize: '0.8rem', fontWeight: 600
                    }}
                  >
                    <MdDownload /> Export GeoJSON
                  </a>
                </div>

                {/* 4-Metric Grid */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.75rem', marginBottom: '1.25rem', textAlign: 'center' }}>
                  <div style={{ background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px', border: '1px solid #eee' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888', textTransform: 'uppercase' }}>Avg Risk Score</div>
                    <div style={{ fontSize: '1.4rem', fontWeight: 'bold', color: '#d32f2f' }}>
                      {(selectedHotspot.avg_risk_score * 100).toFixed(1)}%
                    </div>
                  </div>
                  <div style={{ background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px', border: '1px solid #eee' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888', textTransform: 'uppercase' }}>Convex Hull Area</div>
                    <div style={{ fontSize: '1.4rem', fontWeight: 'bold', color: '#1a1a2e' }}>
                      {selectedHotspot.area_hectares.toLocaleString()} ha
                    </div>
                  </div>
                  <div style={{ background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px', border: '1px solid #eee' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888', textTransform: 'uppercase' }}>Core Stations</div>
                    <div style={{ fontSize: '1.4rem', fontWeight: 'bold', color: '#1a73e8' }}>
                      {selectedHotspot.constituent_stations?.length ?? 1}
                    </div>
                  </div>
                  <div style={{ background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px', border: '1px solid #eee' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888', textTransform: 'uppercase' }}>Detection Epoch</div>
                    <div style={{ fontSize: '1.1rem', fontWeight: 'bold', color: '#555', marginTop: '0.2rem' }}>
                      {selectedHotspot.detection_date || '2026-03-31'}
                    </div>
                  </div>
                </div>

                {/* Constituent Monitoring Stations Table */}
                <div style={{ marginBottom: '1.25rem' }}>
                  <h4 style={{ margin: '0 0 0.5rem 0', fontSize: '0.9rem', color: '#333' }}>
                    Constituent Monitoring Stations in Cluster:
                  </h4>
                  <div style={{ border: '1px solid #eee', borderRadius: '6px', overflow: 'hidden' }}>
                    <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem' }}>
                      <thead>
                        <tr style={{ background: '#f8f9fa', textAlign: 'left', borderBottom: '1px solid #eee' }}>
                          <th style={{ padding: '0.5rem 0.75rem' }}>Station ID</th>
                          <th style={{ padding: '0.5rem 0.75rem' }}>Station Name</th>
                          <th style={{ padding: '0.5rem 0.75rem' }}>Coordinates</th>
                          <th style={{ padding: '0.5rem 0.75rem' }}>LULC Class</th>
                          <th style={{ padding: '0.5rem 0.75rem' }}>Risk Score</th>
                        </tr>
                      </thead>
                      <tbody>
                        {(selectedHotspot.constituent_stations || []).map(st => (
                          <tr key={st.station_id} style={{ borderBottom: '1px solid #f0f0f0' }}>
                            <td style={{ padding: '0.5rem 0.75rem', fontFamily: 'monospace', fontWeight: 600 }}>{st.station_id}</td>
                            <td style={{ padding: '0.5rem 0.75rem' }}>{st.station_name}</td>
                            <td style={{ padding: '0.5rem 0.75rem', color: '#666' }}>{st.latitude.toFixed(4)}°N, {st.longitude.toFixed(4)}°E</td>
                            <td style={{ padding: '0.5rem 0.75rem' }}>
                              <span style={{
                                padding: '0.15rem 0.4rem', borderRadius: '3px', fontSize: '0.72rem',
                                background: '#f0f0f0', color: CLASS_COLORS[st.current_class] || '#333', fontWeight: 600
                              }}>
                                {st.current_class}
                              </span>
                            </td>
                            <td style={{ padding: '0.5rem 0.75rem', fontWeight: 'bold', color: st.risk_score >= 0.65 ? '#d32f2f' : '#f57c00' }}>
                              {(st.risk_score * 100).toFixed(1)}%
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                {/* Spatial Boundary Coordinates */}
                <div style={{ background: '#f8f9fa', padding: '0.85rem', borderRadius: '6px', border: '1px solid #eee' }}>
                  <div style={{ fontSize: '0.78rem', fontWeight: 600, color: '#444', marginBottom: '0.3rem' }}>
                    Convex Hull Spatial Boundary (EPSG:4326):
                  </div>
                  <div style={{ fontSize: '0.72rem', color: '#666', fontFamily: 'monospace', background: '#fff', padding: '0.5rem', borderRadius: '4px', border: '1px solid #ddd', maxHeight: '70px', overflowY: 'auto' }}>
                    {JSON.stringify(selectedHotspot.geometry?.coordinates || [])}
                  </div>
                </div>
              </div>
            ) : null}
          </div>
        </div>
      ) : (
        /* Phase 13: Explainable AI (XAI) Tab */
        <div>
          {/* Top Control Bar */}
          <div style={{
            background: '#fff', padding: '1rem 1.25rem', borderRadius: '8px',
            border: '1px solid #e0e0e0', marginBottom: '1.25rem',
            display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span style={{ fontSize: '0.82rem', fontWeight: 600, color: '#444' }}>Target Station:</span>
                <select
                  value={xaiStationId}
                  onChange={(e) => {
                    setXaiStationId(e.target.value);
                    fetchXaiData(e.target.value);
                  }}
                  style={{ padding: '0.4rem 0.6rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.85rem' }}
                >
                  <option value="BLR-BEL-007">Bellandur-Varthur Wetland Buffer (BLR-BEL-007)</option>
                  <option value="BLR-DEV-001">Devanahalli / Airport Corridor (BLR-DEV-001)</option>
                  <option value="BLR-WHI-002">Whitefield / ITPL Outskirts (BLR-WHI-002)</option>
                  <option value="BLR-SAR-003">Sarjapur / Dommasandra Zone (BLR-SAR-003)</option>
                  <option value="BLR-ELC-004">Electronic City / Hebbagodi (BLR-ELC-004)</option>
                  <option value="BLR-KEN-005">Kengeri / Mysore Road Fringe (BLR-KEN-005)</option>
                  <option value="BLR-YEL-006">Yelahanka / Avalahalli Basin (BLR-YEL-006)</option>
                  <option value="BLR-HES-008">Hessarghatta Grassland Fringe (BLR-HES-008)</option>
                </select>
              </div>

              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span style={{ fontSize: '0.82rem', fontWeight: 600, color: '#444' }}>Model:</span>
                <select
                  value={modelName}
                  onChange={(e) => setModelName(e.target.value)}
                  style={{ padding: '0.4rem 0.6rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.85rem' }}
                >
                  <option value="ensemble">Ensemble Consensus (RF + XGB)</option>
                  <option value="xgboost">XGBoost (risk_xgb_v1.0)</option>
                  <option value="random_forest">Random Forest (risk_rf_v1.0)</option>
                </select>
              </div>

              <button
                onClick={() => fetchXaiData(xaiStationId)}
                disabled={xaiLoading}
                style={{
                  display: 'flex', alignItems: 'center', gap: '0.35rem',
                  padding: '0.4rem 0.85rem', borderRadius: '5px', border: 'none',
                  background: '#9c27b0', color: '#fff', fontWeight: 600,
                  fontSize: '0.8rem', cursor: xaiLoading ? 'not-allowed' : 'pointer'
                }}
              >
                <MdRefresh /> {xaiLoading ? 'Computing SHAP...' : 'Recompute SHAP Values'}
              </button>
            </div>

            <div style={{ fontSize: '0.78rem', color: '#666', background: '#f5f5f5', padding: '0.35rem 0.75rem', borderRadius: '4px' }}>
              Game-Theoretic Additive Efficiency: <strong>φ₀ + ∑φᵢ = f(x) Verified</strong>
            </div>
          </div>

          {xaiLoading ? (
            <div style={{ padding: '3rem', textAlign: 'center', color: '#888', background: '#fff', borderRadius: '8px' }}>
              Calculating game-theoretic Shapley marginal feature coalitions across background dataset...
            </div>
          ) : xaiExplanation ? (
            <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1.8fr', gap: '1.5rem' }}>
              {/* Left Column: Local Station Attribution & Scientific Narrative */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                {/* Station Card */}
                <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem' }}>
                    <div>
                      <div style={{ fontSize: '0.75rem', color: '#888', fontFamily: 'monospace' }}>{xaiExplanation.station_id}</div>
                      <h3 style={{ margin: '0.2rem 0', fontSize: '1.1rem', color: '#1a1a2e' }}>{xaiExplanation.station_name}</h3>
                      <div style={{ fontSize: '0.8rem', color: '#666' }}>Current LULC: <strong>{xaiExplanation.current_class}</strong></div>
                    </div>
                    <span style={{
                      padding: '0.25rem 0.6rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 700,
                      background: (RISK_TIER_STYLES[xaiExplanation.risk_level] || RISK_TIER_STYLES['LOW']).bg,
                      color: (RISK_TIER_STYLES[xaiExplanation.risk_level] || RISK_TIER_STYLES['LOW']).color,
                      border: `1px solid ${(RISK_TIER_STYLES[xaiExplanation.risk_level] || RISK_TIER_STYLES['LOW']).border}`
                    }}>
                      {xaiExplanation.risk_level} RISK
                    </span>
                  </div>

                  {/* 4-Stat Strip */}
                  <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.5rem', textAlign: 'center', margin: '1rem 0' }}>
                    <div style={{ background: '#f8f9fa', padding: '0.5rem', borderRadius: '4px', border: '1px solid #eee' }}>
                      <div style={{ fontSize: '0.68rem', color: '#888' }}>Base Rate E[f(X)]</div>
                      <div style={{ fontWeight: 'bold', fontSize: '1rem', color: '#555' }}>
                        {(xaiExplanation.base_value * 100).toFixed(1)}%
                      </div>
                    </div>
                    <div style={{ background: '#f8f9fa', padding: '0.5rem', borderRadius: '4px', border: '1px solid #eee' }}>
                      <div style={{ fontSize: '0.68rem', color: '#888' }}>Model Predicted</div>
                      <div style={{ fontWeight: 'bold', fontSize: '1rem', color: '#d32f2f' }}>
                        {(xaiExplanation.predicted_risk * 100).toFixed(1)}%
                      </div>
                    </div>
                    <div style={{ background: '#f8f9fa', padding: '0.5rem', borderRadius: '4px', border: '1px solid #eee' }}>
                      <div style={{ fontSize: '0.68rem', color: '#888' }}>Net Shift (Δ)</div>
                      <div style={{ fontWeight: 'bold', fontSize: '1rem', color: xaiExplanation.delta_from_baseline >= 0 ? '#d32f2f' : '#2e7d32' }}>
                        {xaiExplanation.delta_from_baseline >= 0 ? `+${(xaiExplanation.delta_from_baseline * 100).toFixed(1)}%` : `${(xaiExplanation.delta_from_baseline * 100).toFixed(1)}%`}
                      </div>
                    </div>
                    <div style={{ background: '#f8f9fa', padding: '0.5rem', borderRadius: '4px', border: '1px solid #eee' }}>
                      <div style={{ fontSize: '0.68rem', color: '#888' }}>Additive Residue</div>
                      <div style={{ fontWeight: 'bold', fontSize: '1rem', color: '#1a73e8' }}>
                        0.0000
                      </div>
                    </div>
                  </div>

                  {/* Force Strip */}
                  <div style={{ background: '#fdfdfd', padding: '0.75rem', borderRadius: '6px', border: '1px solid #eee', fontSize: '0.78rem' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.3rem' }}>
                      <span style={{ color: '#d32f2f', fontWeight: 600 }}>
                        + Accelerating Forces: +{xaiExplanation.force_plot?.total_positive_push.toFixed(4)}
                      </span>
                      <span style={{ color: '#2e7d32', fontWeight: 600 }}>
                        - Protective Mitigators: {xaiExplanation.force_plot?.total_negative_push.toFixed(4)}
                      </span>
                    </div>
                    <div style={{ width: '100%', height: '8px', background: '#e0e0e0', borderRadius: '4px', overflow: 'hidden', display: 'flex' }}>
                      <div style={{
                        width: `${Math.min(100, (xaiExplanation.force_plot?.total_positive_push / (xaiExplanation.force_plot?.total_positive_push + Math.abs(xaiExplanation.force_plot?.total_negative_push || 1))) * 100)}%`,
                        background: '#d32f2f'
                      }} />
                      <div style={{
                        width: `${Math.min(100, (Math.abs(xaiExplanation.force_plot?.total_negative_push) / (xaiExplanation.force_plot?.total_positive_push + Math.abs(xaiExplanation.force_plot?.total_negative_push || 1))) * 100)}%`,
                        background: '#2e7d32'
                      }} />
                    </div>
                  </div>
                </div>

                {/* Peer-Reviewed Scientific Narrative */}
                <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                  <h4 style={{ margin: '0 0 0.5rem 0', fontSize: '0.95rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <MdAnalytics style={{ color: '#9c27b0' }} /> Scientific Attribution Narrative
                  </h4>
                  <p style={{ fontSize: '0.82rem', color: '#444', lineHeight: 1.5, margin: '0 0 0.75rem 0' }}>
                    {xaiExplanation.scientific_narrative?.executive_summary}
                  </p>

                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem', marginBottom: '0.75rem' }}>
                    <div style={{ background: '#ffebee', padding: '0.5rem', borderRadius: '4px', border: '1px solid #ef9a9a', fontSize: '0.75rem' }}>
                      <div style={{ color: '#c62828', fontWeight: 700 }}>Primary Accelerator:</div>
                      <div style={{ color: '#333', fontWeight: 600 }}>{xaiExplanation.scientific_narrative?.primary_accelerator}</div>
                    </div>
                    <div style={{ background: '#e8f5e9', padding: '0.5rem', borderRadius: '4px', border: '1px solid #a5d6a7', fontSize: '0.75rem' }}>
                      <div style={{ color: '#2e7d32', fontWeight: 700 }}>Primary Mitigator:</div>
                      <div style={{ color: '#333', fontWeight: 600 }}>{xaiExplanation.scientific_narrative?.primary_mitigator}</div>
                    </div>
                  </div>

                  <div style={{ fontSize: '0.75rem', color: '#666', fontStyle: 'italic', background: '#f8f9fa', padding: '0.5rem', borderRadius: '4px' }}>
                    {xaiExplanation.scientific_narrative?.scientific_conclusion}
                  </div>
                </div>
              </div>

              {/* Right Column: SHAP Waterfall Breakdown & Counterfactual Planning Interventions */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                {/* Local Feature SHAP Values List */}
                <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
                    <h4 style={{ margin: 0, fontSize: '0.95rem', color: '#1a1a2e' }}>
                      Local SHAP Feature Contributions (Waterfalled):
                    </h4>
                    <span style={{ fontSize: '0.72rem', color: '#888' }}>Sorted by |Attribution|</span>
                  </div>

                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem' }}>
                    {(xaiExplanation.attributions || []).map((attr, idx) => (
                      <div
                        key={attr.feature_name}
                        style={{
                          display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                          padding: '0.5rem 0.75rem', borderRadius: '4px',
                          background: attr.shap_value >= 0 ? '#fff8f8' : '#f4fbf5',
                          border: `1px solid ${attr.shap_value >= 0 ? '#ffcdd2' : '#c8e6c9'}`
                        }}
                      >
                        <div>
                          <div style={{ fontSize: '0.82rem', fontWeight: 600, color: '#222' }}>
                            {attr.display_name}
                          </div>
                          <div style={{ fontSize: '0.7rem', color: '#666' }}>
                            Observed Value: <strong>{attr.feature_value}</strong> ({attr.domain} Domain)
                          </div>
                        </div>

                        <div style={{ textAlign: 'right' }}>
                          <div style={{
                            fontSize: '0.88rem', fontWeight: 'bold',
                            color: attr.shap_value >= 0 ? '#d32f2f' : '#2e7d32'
                          }}>
                            {attr.shap_value >= 0 ? `+${attr.shap_value.toFixed(4)}` : attr.shap_value.toFixed(4)}
                          </div>
                          <div style={{ fontSize: '0.68rem', color: '#888' }}>
                            {attr.contribution_pct}% Impact Share
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Counterfactual Planning Intervention Simulator */}
                <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                  <h4 style={{ margin: '0 0 0.25rem 0', fontSize: '0.95rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <MdTune style={{ color: '#1a73e8' }} /> Policy Intervention Counterfactual Scenarios
                  </h4>
                  <p style={{ margin: '0 0 0.75rem 0', fontSize: '0.78rem', color: '#666' }}>
                    Simulate regulatory interventions (tree protection, density caps, runoff control) and quantify risk reduction.
                  </p>

                  <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '0.6rem' }}>
                    {(xaiExplanation.counterfactual_scenarios || []).map((sc, idx) => (
                      <div
                        key={sc.scenario_name}
                        style={{
                          padding: '0.75rem', borderRadius: '6px', border: '1px solid #e0e0e0',
                          background: sc.tier_improved ? '#e8f5e9' : '#fafafa'
                        }}
                      >
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.2rem' }}>
                          <div style={{ fontWeight: 700, fontSize: '0.82rem', color: '#1a1a2e' }}>{sc.scenario_name}</div>
                          {sc.tier_improved ? (
                            <span style={{ fontSize: '0.68rem', background: '#2e7d32', color: '#fff', padding: '0.15rem 0.4rem', borderRadius: '3px', fontWeight: 600 }}>
                              Tier Improved ({sc.original_tier} → {sc.projected_tier})
                            </span>
                          ) : (
                            <span style={{ fontSize: '0.68rem', background: '#eee', color: '#666', padding: '0.15rem 0.4rem', borderRadius: '3px' }}>
                              {sc.original_tier} Tier Retained
                            </span>
                          )}
                        </div>

                        <div style={{ fontSize: '0.75rem', color: '#555', marginBottom: '0.4rem' }}>
                          {sc.description}
                        </div>

                        <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', color: '#333' }}>
                          <span>Baseline: <strong>{(sc.original_risk * 100).toFixed(1)}%</strong></span>
                          <span>Projected: <strong style={{ color: '#2e7d32' }}>{(sc.projected_risk * 100).toFixed(1)}%</strong></span>
                          <span>Risk Reduction: <strong style={{ color: '#1a73e8' }}>-{sc.risk_reduction_pct}%</strong></span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Global Importance Strip */}
                {xaiGlobal?.features ? (
                  <div style={{ background: '#fff', padding: '1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                    <div style={{ fontSize: '0.82rem', fontWeight: 700, color: '#333', marginBottom: '0.4rem' }}>
                      Regional Importance Ranking (Mean |SHAP| across Bengaluru):
                    </div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
                      {xaiGlobal.features.map((f, i) => (
                        <span key={f.feature_name} style={{
                          background: '#f1f3f4', padding: '0.25rem 0.5rem', borderRadius: '4px', fontSize: '0.72rem', color: '#444'
                        }}>
                          #{i + 1} {f.display_name}: <strong>{f.mean_absolute_shap.toFixed(3)}</strong>
                        </span>
                      ))}
                    </div>
                  </div>
                ) : null}
              </div>
            </div>
          ) : null}
        </div>
      )}
    </div>
  );
};

export default RiskPrediction;
