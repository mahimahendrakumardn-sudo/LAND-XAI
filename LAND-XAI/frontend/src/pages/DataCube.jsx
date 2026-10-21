import React, { useState, useEffect } from 'react';
import { datacubeApi, preprocessingApi, pipelineApi } from '../services/mlApi';
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer,
  AreaChart, Area
} from 'recharts';
import {
  MdLayers, MdTimeline, MdCloudQueue, MdPlayArrow, MdCheckCircle,
  MdWarning, MdLocationOn, MdRefresh, MdAccountTree, MdHistory, MdDoneAll, MdSpeed
} from 'react-icons/md';

const DataCube = () => {
  // State for Data Cube
  const [cubeSummary, setCubeSummary] = useState(null);
  const [spatialUnits, setSpatialUnits] = useState([]);
  const [selectedUnitId, setSelectedUnitId] = useState('BLR-WHI-002');
  const [unitData, setUnitData] = useState(null);
  const [loadingCube, setLoadingCube] = useState(false);

  // State for Preprocessing Pipeline
  const [pipelineStages, setPipelineStages] = useState([]);
  const [testSceneId, setTestSceneId] = useState('S2A_MSIL2A_20240427T050651_R019_T43PHQ_20240427T11');
  const [testCloudCover, setTestCloudCover] = useState(0.0007);
  const [processingResult, setProcessingResult] = useState(null);
  const [processingLoading, setProcessingLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('datacube'); // 'datacube', 'preprocessing', or 'pipeline'

  // State for Phase 15: Self-Updating Pipeline & Lineage
  const [versioningRegistry, setVersioningRegistry] = useState(null);
  const [lineageDAG, setLineageDAG] = useState(null);
  const [cascadeJobs, setCascadeJobs] = useState([]);
  const [cascadeRunning, setCascadeRunning] = useState(false);
  const [latestCascadeResult, setLatestCascadeResult] = useState(null);
  const [ingestSceneId, setIngestSceneId] = useState('S2B_MSIL2A_20261128_T43PGQ_R10m');
  const [ingestDate, setIngestDate] = useState('2026-11-28');
  const [ingestCloud, setIngestCloud] = useState('4.5');
  const [ingestArea, setIngestArea] = useState('Bengaluru Urban');

  useEffect(() => {
    loadCubeData();
    loadPipelineStages();
    loadPipelineData();
  }, []);

  useEffect(() => {
    if (selectedUnitId) {
      loadUnitTimeSeries(selectedUnitId);
    }
  }, [selectedUnitId]);

  const loadCubeData = async () => {
    try {
      setLoadingCube(true);
      const summary = await datacubeApi.getSummary();
      setCubeSummary(summary);
      const units = await datacubeApi.getUnits();
      setSpatialUnits(units);
    } catch (err) {
      console.error('Failed to load cube data:', err);
    } finally {
      setLoadingCube(false);
    }
  };

  const loadUnitTimeSeries = async (locationId) => {
    try {
      const data = await datacubeApi.getTimeSeries(locationId);
      setUnitData(data);
    } catch (err) {
      console.error('Failed to load unit timeseries:', err);
    }
  };

  const loadPipelineStages = async () => {
    try {
      const stages = await preprocessingApi.getPipeline();
      setPipelineStages(stages);
    } catch (err) {
      console.error('Failed to load pipeline stages:', err);
    }
  };

  const handleRunPreprocessing = async () => {
    try {
      setProcessingLoading(true);
      setProcessingResult(null);
      const res = await preprocessingApi.processObservation({
        scene_id: testSceneId,
        source: 'sentinel2',
        cloud_cover_pct: parseFloat(testCloudCover)
      });
      setProcessingResult(res);
    } catch (err) {
      console.error('Preprocessing execution failed:', err);
      alert('Preprocessing execution failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setProcessingLoading(false);
    }
  };

  const loadPipelineData = async () => {
    try {
      const reg = await pipelineApi.getVersioning();
      setVersioningRegistry(reg);
      const dag = await pipelineApi.getLineage({ study_area: ingestArea });
      setLineageDAG(dag);
      const jobs = await pipelineApi.getJobs();
      setCascadeJobs(jobs);
    } catch (err) {
      console.error('Failed to load pipeline data:', err);
    }
  };

  const handleRunCascade = async () => {
    try {
      setCascadeRunning(true);
      setLatestCascadeResult(null);
      const res = await pipelineApi.ingestObservation({
        source: 'sentinel2',
        scene_id: ingestSceneId,
        acquisition_date: ingestDate,
        cloud_cover_pct: parseFloat(ingestCloud),
        study_area_id: 2,
        study_area_name: ingestArea,
        trigger_cascade: true
      });
      setLatestCascadeResult(res);
      await loadPipelineData();
      await loadCubeData();
    } catch (err) {
      console.error('Cascade failed:', err);
      alert('Cascade failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setCascadeRunning(false);
    }
  };

  const handleTriggerRecalculation = async () => {
    try {
      setCascadeRunning(true);
      const res = await pipelineApi.triggerRecalculation({ study_area_name: ingestArea });
      setLatestCascadeResult(res);
      await loadPipelineData();
    } catch (err) {
      console.error('Recalculation failed:', err);
      alert('Recalculation failed: ' + (err.response?.data?.detail || err.message));
    } finally {
      setCascadeRunning(false);
    }
  };

  return (
    <div style={{ padding: '24px', maxWidth: '1400px', margin: '0 auto', color: '#1f2937' }}>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <div>
          <h1 style={{ fontSize: '26px', fontWeight: 'bold', margin: 0, color: '#111827' }}>
            Multi-Temporal Data Cube & Pipeline
          </h1>
          <p style={{ margin: '4px 0 0 0', color: '#6b7280', fontSize: '14px' }}>
            Multi-Temporal Land Cube (2022–2026), Preprocessing & Automated 7-Stage Cascade Pipeline
          </p>
        </div>

        {/* Tab Buttons */}
        <div style={{ display: 'flex', gap: '8px', background: '#e5e7eb', padding: '4px', borderRadius: '8px' }}>
          <button
            onClick={() => setActiveTab('datacube')}
            style={{
              padding: '8px 16px',
              borderRadius: '6px',
              border: 'none',
              fontWeight: '600',
              cursor: 'pointer',
              background: activeTab === 'datacube' ? '#ffffff' : 'transparent',
              color: activeTab === 'datacube' ? '#1d4ed8' : '#4b5563',
              boxShadow: activeTab === 'datacube' ? '0 1px 3px rgba(0,0,0,0.1)' : 'none',
              display: 'flex', alignItems: 'center', gap: '6px'
            }}
          >
            <MdTimeline size={18} /> 2022–2026 Data Cube
          </button>
          <button
            onClick={() => setActiveTab('preprocessing')}
            style={{
              padding: '8px 16px',
              borderRadius: '6px',
              border: 'none',
              fontWeight: '600',
              cursor: 'pointer',
              background: activeTab === 'preprocessing' ? '#ffffff' : 'transparent',
              color: activeTab === 'preprocessing' ? '#1d4ed8' : '#4b5563',
              boxShadow: activeTab === 'preprocessing' ? '0 1px 3px rgba(0,0,0,0.1)' : 'none',
              display: 'flex', alignItems: 'center', gap: '6px'
            }}
          >
            <MdLayers size={18} /> Preprocessing Engine
          </button>
          <button
            onClick={() => setActiveTab('pipeline')}
            style={{
              padding: '8px 16px',
              borderRadius: '6px',
              border: 'none',
              fontWeight: '600',
              cursor: 'pointer',
              background: activeTab === 'pipeline' ? '#ffffff' : 'transparent',
              color: activeTab === 'pipeline' ? '#1d4ed8' : '#4b5563',
              boxShadow: activeTab === 'pipeline' ? '0 1px 3px rgba(0,0,0,0.1)' : 'none',
              display: 'flex', alignItems: 'center', gap: '6px'
            }}
          >
            <MdRefresh size={18} /> Self-Updating Pipeline
          </button>
        </div>
      </div>

      {/* Overview Stat Cards */}
      {cubeSummary && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginBottom: '24px' }}>
          <div style={{ background: '#ffffff', padding: '16px', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
            <div style={{ fontSize: '12px', color: '#6b7280', textTransform: 'uppercase', fontWeight: 'bold' }}>Temporal Range</div>
            <div style={{ fontSize: '22px', fontWeight: 'bold', color: '#1d4ed8', marginTop: '4px' }}>
              {cubeSummary.temporal_range.start_year} – {cubeSummary.temporal_range.end_year}
            </div>
            <div style={{ fontSize: '12px', color: '#10b981', marginTop: '2px' }}>5 Annual Iterations + Intra-Annual</div>
          </div>

          <div style={{ background: '#ffffff', padding: '16px', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
            <div style={{ fontSize: '12px', color: '#6b7280', textTransform: 'uppercase', fontWeight: 'bold' }}>Spatial Sampling Units</div>
            <div style={{ fontSize: '22px', fontWeight: 'bold', color: '#111827', marginTop: '4px' }}>
              {cubeSummary.total_spatial_units} Pilot Stations
            </div>
            <div style={{ fontSize: '12px', color: '#6b7280', marginTop: '2px' }}>Bengaluru Urban Expansion Zones</div>
          </div>

          <div style={{ background: '#ffffff', padding: '16px', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
            <div style={{ fontSize: '12px', color: '#6b7280', textTransform: 'uppercase', fontWeight: 'bold' }}>Cube Observations</div>
            <div style={{ fontSize: '22px', fontWeight: 'bold', color: '#111827', marginTop: '4px' }}>
              {cubeSummary.total_observations} Observations
            </div>
            <div style={{ fontSize: '12px', color: '#6b7280', marginTop: '2px' }}>Bi-Annual (Dry & Wet Seasons)</div>
          </div>

          <div style={{ background: '#ffffff', padding: '16px', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
            <div style={{ fontSize: '12px', color: '#6b7280', textTransform: 'uppercase', fontWeight: 'bold' }}>Study Region</div>
            <div style={{ fontSize: '22px', fontWeight: 'bold', color: '#111827', marginTop: '4px' }}>
              {cubeSummary.study_area_name}
            </div>
            <div style={{ fontSize: '12px', color: '#6b7280', marginTop: '2px' }}>BBox: [77.46°, 12.73° – 77.78°, 13.14°]</div>
          </div>
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 1: DATA CUBE VIEW */}
      {/* ========================================================================= */}
      {activeTab === 'datacube' && (
        <div>
          {/* Spatial Unit Selector */}
          <div style={{ background: '#ffffff', padding: '16px 20px', borderRadius: '8px', border: '1px solid #e5e7eb', marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '16px' }}>
            <label style={{ fontWeight: '600', fontSize: '14px', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <MdLocationOn size={18} color="#dc2626" /> Select Spatial Unit:
            </label>
            <select
              value={selectedUnitId}
              onChange={(e) => setSelectedUnitId(e.target.value)}
              style={{ padding: '8px 12px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '14px', flex: 1, maxWidth: '500px' }}
            >
              {spatialUnits.map((u) => (
                <option key={u.location_id} value={u.location_id}>
                  {u.location_id} — {u.name} ({u.zone})
                </option>
              ))}
            </select>

            {unitData?.summary && (
              <div style={{ marginLeft: 'auto', display: 'flex', gap: '12px', alignItems: 'center' }}>
                <span style={{
                  padding: '4px 10px',
                  borderRadius: '12px',
                  fontSize: '12px',
                  fontWeight: 'bold',
                  background: unitData.summary.is_transformed ? '#fef2f2' : '#f0fdf4',
                  color: unitData.summary.is_transformed ? '#b91c1c' : '#15803d',
                  border: `1px solid ${unitData.summary.is_transformed ? '#fca5a5' : '#86efac'}`
                }}>
                  {unitData.summary.trajectory_type}
                </span>
                <span style={{ fontSize: '13px', color: '#4b5563' }}>
                  <strong>{unitData.summary.initial_class_2022}</strong> → <strong>{unitData.summary.latest_class_2026}</strong>
                </span>
              </div>
            )}
          </div>

          {/* Charts Row */}
          {unitData && (
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px', marginBottom: '24px' }}>
              {/* Spectral Indices Evolution */}
              <div style={{ background: '#ffffff', padding: '20px', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
                <h3 style={{ fontSize: '16px', fontWeight: 'bold', margin: '0 0 4px 0', color: '#111827' }}>
                  Spectral Indices Evolution (2022–2026)
                </h3>
                <p style={{ fontSize: '12px', color: '#6b7280', margin: '0 0 16px 0' }}>
                  Vegetation Index (NDVI) vs Built-up Index (NDBI) indicating land transformation
                </p>
                <div style={{ height: '280px' }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={unitData.timeseries}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
                      <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                      <YAxis domain={[-0.4, 0.8]} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Legend />
                      <Line type="monotone" dataKey="ndvi" name="NDVI (Vegetation)" stroke="#16a34a" strokeWidth={2} dot={{ r: 3 }} />
                      <Line type="monotone" dataKey="ndbi" name="NDBI (Built-up)" stroke="#dc2626" strokeWidth={2} dot={{ r: 3 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* LULC Probabilities Evolution */}
              <div style={{ background: '#ffffff', padding: '20px', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
                <h3 style={{ fontSize: '16px', fontWeight: 'bold', margin: '0 0 4px 0', color: '#111827' }}>
                  AI LULC Class Probabilities (2022–2026)
                </h3>
                <p style={{ fontSize: '12px', color: '#6b7280', margin: '0 0 16px 0' }}>
                  Posterior probability distribution shifts over the 5-year observation sequence
                </p>
                <div style={{ height: '280px' }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={unitData.timeseries}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
                      <XAxis dataKey="date" tick={{ fontSize: 10 }} />
                      <YAxis domain={[0, 1.0]} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Legend />
                      <Area type="monotone" dataKey="builtup_prob" name="Built-up" stackId="1" stroke="#dc2626" fill="#f87171" fillOpacity={0.6} />
                      <Area type="monotone" dataKey="cropland_prob" name="Cropland" stackId="1" stroke="#ca8a04" fill="#fde047" fillOpacity={0.6} />
                      <Area type="monotone" dataKey="vegetation_prob" name="Vegetation" stackId="1" stroke="#16a34a" fill="#86efac" fillOpacity={0.6} />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          )}

          {/* Observations Sequence Table */}
          {unitData && (
            <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', overflow: 'hidden' }}>
              <div style={{ padding: '16px 20px', borderBottom: '1px solid #e5e7eb', fontWeight: 'bold', fontSize: '15px' }}>
                Multi-Temporal Sequence Table ({unitData.location_id}: {unitData.name})
              </div>
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '13px' }}>
                  <thead>
                    <tr style={{ background: '#f9fafb', color: '#4b5563', borderBottom: '1px solid #e5e7eb' }}>
                      <th style={{ padding: '12px 16px' }}>Observation Date</th>
                      <th style={{ padding: '12px 16px' }}>Year</th>
                      <th style={{ padding: '12px 16px' }}>Season</th>
                      <th style={{ padding: '12px 16px' }}>Classified LULC</th>
                      <th style={{ padding: '12px 16px' }}>NDVI</th>
                      <th style={{ padding: '12px 16px' }}>NDBI</th>
                      <th style={{ padding: '12px 16px' }}>Built-up Prob</th>
                      <th style={{ padding: '12px 16px' }}>Cropland Prob</th>
                    </tr>
                  </thead>
                  <tbody>
                    {unitData.timeseries.map((obs, idx) => (
                      <tr key={idx} style={{ borderBottom: '1px solid #f3f4f6', background: idx % 2 === 0 ? '#ffffff' : '#fcfcfc' }}>
                        <td style={{ padding: '10px 16px', fontWeight: '600' }}>{obs.date}</td>
                        <td style={{ padding: '10px 16px' }}>{obs.year}</td>
                        <td style={{ padding: '10px 16px', textTransform: 'capitalize' }}>{obs.season.replace('_', ' ')}</td>
                        <td style={{ padding: '10px 16px' }}>
                          <span style={{
                            padding: '3px 8px', borderRadius: '4px', fontSize: '11px', fontWeight: 'bold',
                            background: obs.lulc === 'Built-up' ? '#fee2e2' : obs.lulc === 'Cropland' ? '#fef9c3' : '#dcfce7',
                            color: obs.lulc === 'Built-up' ? '#991b1b' : obs.lulc === 'Cropland' ? '#854d0e' : '#166534'
                          }}>
                            {obs.lulc}
                          </span>
                        </td>
                        <td style={{ padding: '10px 16px', color: '#16a34a', fontWeight: '600' }}>{obs.ndvi}</td>
                        <td style={{ padding: '10px 16px', color: '#dc2626', fontWeight: '600' }}>{obs.ndbi}</td>
                        <td style={{ padding: '10px 16px' }}>{(obs.builtup_prob * 100).toFixed(0)}%</td>
                        <td style={{ padding: '10px 16px' }}>{(obs.cropland_prob * 100).toFixed(0)}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 2: PREPROCESSING ENGINE */}
      {/* ========================================================================= */}
      {activeTab === 'preprocessing' && (
        <div>
          {/* Preprocessing Architecture Stages */}
          <div style={{ background: '#ffffff', padding: '20px', borderRadius: '8px', border: '1px solid #e5e7eb', marginBottom: '24px' }}>
            <h3 style={{ fontSize: '16px', fontWeight: 'bold', margin: '0 0 16px 0', color: '#111827' }}>
              Scientific Preprocessing Pipeline Architecture
            </h3>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(6, 1fr)', gap: '12px' }}>
              {pipelineStages.map((stage) => (
                <div key={stage.stage} style={{
                  background: '#f8fafc',
                  border: '1px solid #e2e8f0',
                  borderRadius: '6px',
                  padding: '12px',
                  display: 'flex', flexDirection: 'column'
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '6px' }}>
                    <span style={{ background: '#1d4ed8', color: '#ffffff', borderRadius: '50%', width: '20px', height: '20px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '11px', fontWeight: 'bold' }}>
                      {stage.stage}
                    </span>
                    <span style={{ fontWeight: 'bold', fontSize: '13px', color: '#0f172a' }}>{stage.name}</span>
                  </div>
                  <div style={{ fontSize: '11px', color: '#64748b', lineHeight: '1.4' }}>
                    {stage.description}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Execution Form */}
          <div style={{ background: '#ffffff', padding: '20px', borderRadius: '8px', border: '1px solid #e5e7eb', marginBottom: '24px' }}>
            <h3 style={{ fontSize: '16px', fontWeight: 'bold', margin: '0 0 12px 0', color: '#111827' }}>
              Execute Observation Preprocessing
            </h3>
            <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr auto', gap: '16px', alignItems: 'flex-end' }}>
              <div>
                <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>Scene Identifier (Sentinel-2 L2A)</label>
                <input
                  type="text"
                  value={testSceneId}
                  onChange={(e) => setTestSceneId(e.target.value)}
                  style={{ width: '100%', padding: '8px 12px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                />
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>Cloud Cover (%)</label>
                <input
                  type="number"
                  step="0.001"
                  value={testCloudCover}
                  onChange={(e) => setTestCloudCover(e.target.value)}
                  style={{ width: '100%', padding: '8px 12px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                />
              </div>

              <button
                onClick={handleRunPreprocessing}
                disabled={processingLoading}
                style={{
                  padding: '9px 24px',
                  background: processingLoading ? '#9ca3af' : '#1d4ed8',
                  color: '#ffffff',
                  border: 'none',
                  borderRadius: '6px',
                  fontWeight: '600',
                  cursor: processingLoading ? 'not-allowed' : 'pointer',
                  display: 'flex', alignItems: 'center', gap: '6px', fontSize: '14px'
                }}
              >
                <MdPlayArrow size={18} /> {processingLoading ? 'Processing...' : 'Run Pipeline'}
              </button>
            </div>
          </div>

          {/* Processing Result & Audit Logs */}
          {processingResult && (
            <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', overflow: 'hidden' }}>
              <div style={{ padding: '16px 20px', background: '#f8fafc', borderBottom: '1px solid #e2e8f0', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <span style={{ fontWeight: 'bold', fontSize: '15px' }}>Job Execution Output: {processingResult.job_id}</span>
                  <span style={{ marginLeft: '12px', fontSize: '12px', color: '#64748b' }}>Elapsed: {processingResult.elapsed_seconds}s</span>
                </div>
                <span style={{ background: '#dcfce7', color: '#166534', padding: '4px 10px', borderRadius: '12px', fontSize: '12px', fontWeight: 'bold' }}>
                  {processingResult.status}
                </span>
              </div>

              {/* Metrics Summary Grid */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px', padding: '20px', borderBottom: '1px solid #e5e7eb' }}>
                <div style={{ background: '#f8fafc', padding: '12px', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
                  <div style={{ fontSize: '12px', fontWeight: 'bold', color: '#64748b' }}>Cloud Screening</div>
                  <div style={{ fontSize: '18px', fontWeight: 'bold', color: '#1e293b', marginTop: '4px' }}>
                    {processingResult.cloud_screening?.valid_ratio ? `${(processingResult.cloud_screening.valid_ratio * 100).toFixed(1)}% Clear` : 'Passed'}
                  </div>
                  <div style={{ fontSize: '11px', color: '#64748b', marginTop: '2px' }}>
                    Masked: {processingResult.cloud_screening?.masked_percentage}% pixels
                  </div>
                </div>

                <div style={{ background: '#f8fafc', padding: '12px', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
                  <div style={{ fontSize: '12px', fontWeight: 'bold', color: '#64748b' }}>Vegetation Health (NDVI)</div>
                  <div style={{ fontSize: '18px', fontWeight: 'bold', color: '#16a34a', marginTop: '4px' }}>
                    Mean {processingResult.indices_summary?.mean_ndvi} (Max {processingResult.indices_summary?.max_ndvi})
                  </div>
                  <div style={{ fontSize: '11px', color: '#64748b', marginTop: '2px' }}>
                    Vegetation Fraction: {((processingResult.indices_summary?.vegetation_fraction || 0) * 100).toFixed(1)}%
                  </div>
                </div>

                <div style={{ background: '#f8fafc', padding: '12px', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
                  <div style={{ fontSize: '12px', fontWeight: 'bold', color: '#64748b' }}>Built-Up Index (NDBI)</div>
                  <div style={{ fontSize: '18px', fontWeight: 'bold', color: '#dc2626', marginTop: '4px' }}>
                    Mean {processingResult.indices_summary?.mean_ndbi}
                  </div>
                  <div style={{ fontSize: '11px', color: '#64748b', marginTop: '2px' }}>
                    Built-up Fraction: {((processingResult.indices_summary?.builtup_fraction || 0) * 100).toFixed(1)}%
                  </div>
                </div>
              </div>

              {/* Execution Logs */}
              <div style={{ padding: '20px' }}>
                <h4 style={{ margin: '0 0 12px 0', fontSize: '14px', fontWeight: 'bold', color: '#334155' }}>
                  Stage-by-Stage Processing Logs:
                </h4>
                <div style={{ background: '#0f172a', color: '#e2e8f0', borderRadius: '6px', padding: '16px', fontFamily: 'monospace', fontSize: '12px', maxHeight: '240px', overflowY: 'auto' }}>
                  {processingResult.logs?.map((log, i) => (
                    <div key={i} style={{ marginBottom: '4px', display: 'flex', gap: '8px' }}>
                      <span style={{ color: '#64748b' }}>[{log.timestamp?.slice(11, 19)}]</span>
                      <span style={{ color: '#38bdf8', fontWeight: 'bold' }}>[{log.stage}]</span>
                      <span style={{ color: log.status === 'FAILED' ? '#f87171' : log.status === 'COMPLETED' || log.status === 'PASSED' ? '#4ade80' : '#e2e8f0' }}>
                        {log.message}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ========================================================================= */}
      {/* TAB 3: SELF-UPDATING PIPELINE & PROVENANCE LINEAGE (PHASE 15) */}
      {/* ========================================================================= */}
      {activeTab === 'pipeline' && (
        <div>
          {/* Versioning & Registry KPI Bar */}
          {versioningRegistry && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: '16px', marginBottom: '24px' }}>
              <div style={{ background: '#ffffff', padding: '16px', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
                <div style={{ fontSize: '11px', color: '#6b7280', textTransform: 'uppercase', fontWeight: 'bold' }}>Data Cube Version</div>
                <div style={{ fontSize: '16px', fontWeight: 'bold', color: '#1d4ed8', marginTop: '4px' }}>
                  {versioningRegistry.datacube_version}
                </div>
                <div style={{ fontSize: '11px', color: '#10b981', marginTop: '2px' }}>Temporal Depth: {versioningRegistry.active_epoch_depth} Epochs</div>
              </div>

              <div style={{ background: '#ffffff', padding: '16px', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
                <div style={{ fontSize: '11px', color: '#6b7280', textTransform: 'uppercase', fontWeight: 'bold' }}>LULC Ensemble Model</div>
                <div style={{ fontSize: '16px', fontWeight: 'bold', color: '#111827', marginTop: '4px' }}>
                  {versioningRegistry.lulc_model_version}
                </div>
                <div style={{ fontSize: '11px', color: '#6b7280', marginTop: '2px' }}>RF + XGBoost + Prithvi-EO</div>
              </div>

              <div style={{ background: '#ffffff', padding: '16px', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
                <div style={{ fontSize: '11px', color: '#6b7280', textTransform: 'uppercase', fontWeight: 'bold' }}>Risk Engine Version</div>
                <div style={{ fontSize: '16px', fontWeight: 'bold', color: '#111827', marginTop: '4px' }}>
                  {versioningRegistry.risk_model_version}
                </div>
                <div style={{ fontSize: '11px', color: '#6b7280', marginTop: '2px' }}>Multi-Horizon Gradient Boost</div>
              </div>

              <div style={{ background: '#ffffff', padding: '16px', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
                <div style={{ fontSize: '11px', color: '#6b7280', textTransform: 'uppercase', fontWeight: 'bold' }}>Ingested Observations</div>
                <div style={{ fontSize: '16px', fontWeight: 'bold', color: '#111827', marginTop: '4px' }}>
                  {versioningRegistry.total_observations_ingested} Scenes
                </div>
                <div style={{ fontSize: '11px', color: '#6b7280', marginTop: '2px' }}>Last: {versioningRegistry.last_ingestion_date ? new Date(versioningRegistry.last_ingestion_date).toLocaleDateString() : 'N/A'}</div>
              </div>

              <div style={{ background: '#ffffff', padding: '16px', borderRadius: '8px', border: '1px solid #e5e7eb', boxShadow: '0 1px 2px rgba(0,0,0,0.05)' }}>
                <div style={{ fontSize: '11px', color: '#6b7280', textTransform: 'uppercase', fontWeight: 'bold' }}>System Integrity</div>
                <div style={{ fontSize: '14px', fontWeight: 'bold', color: '#16a34a', marginTop: '4px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <MdCheckCircle size={16} /> {versioningRegistry.system_integrity}
                </div>
                <div style={{ fontSize: '11px', color: '#10b981', marginTop: '2px' }}>Synchronized & Validated</div>
              </div>
            </div>
          )}

          {/* Observation Ingestion & Cascade Runner Card */}
          <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', padding: '24px', marginBottom: '24px', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
              <div>
                <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 'bold', color: '#111827', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <MdSpeed size={20} color="#1d4ed8" /> Automated 7-Stage Cascade Pipeline Execution
                </h3>
                <p style={{ margin: '4px 0 0 0', color: '#6b7280', fontSize: '13px' }}>
                  Ingest incoming satellite observations to trigger the automated cascade: Preprocessing → Data Cube → Inference → Verification → Memory Sync → Risk Re-calc → Early Warning & SMS.
                </p>
              </div>

              <button
                onClick={handleTriggerRecalculation}
                disabled={cascadeRunning}
                style={{
                  background: '#f1f5f9',
                  color: '#334155',
                  border: '1px solid #cbd5e1',
                  borderRadius: '6px',
                  padding: '8px 14px',
                  fontSize: '13px',
                  fontWeight: '600',
                  cursor: cascadeRunning ? 'not-allowed' : 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px'
                }}
              >
                <MdRefresh size={16} /> Recalculate Models Only
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px', marginBottom: '16px' }}>
              <div>
                <label style={{ display: 'block', fontSize: '12px', fontWeight: 'bold', color: '#374151', marginBottom: '4px' }}>Scene Identifier</label>
                <input
                  type="text"
                  value={ingestSceneId}
                  onChange={(e) => setIngestSceneId(e.target.value)}
                  style={{ width: '100%', padding: '8px 12px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px' }}
                />
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '12px', fontWeight: 'bold', color: '#374151', marginBottom: '4px' }}>Acquisition Date</label>
                <input
                  type="date"
                  value={ingestDate}
                  onChange={(e) => setIngestDate(e.target.value)}
                  style={{ width: '100%', padding: '8px 12px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px' }}
                />
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '12px', fontWeight: 'bold', color: '#374151', marginBottom: '4px' }}>Cloud Cover (%)</label>
                <input
                  type="number"
                  step="0.1"
                  value={ingestCloud}
                  onChange={(e) => setIngestCloud(e.target.value)}
                  style={{ width: '100%', padding: '8px 12px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px' }}
                />
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '12px', fontWeight: 'bold', color: '#374151', marginBottom: '4px' }}>Study Region</label>
                <select
                  value={ingestArea}
                  onChange={(e) => setIngestArea(e.target.value)}
                  style={{ width: '100%', padding: '8px 12px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', background: '#fff' }}
                >
                  <option value="Bengaluru Urban">Bengaluru Urban (Pilot Region)</option>
                  <option value="Karnataka State">Karnataka State (Full Extent)</option>
                </select>
              </div>
            </div>

            <button
              onClick={handleRunCascade}
              disabled={cascadeRunning}
              style={{
                background: '#1d4ed8',
                color: '#ffffff',
                border: 'none',
                borderRadius: '6px',
                padding: '10px 20px',
                fontSize: '14px',
                fontWeight: '600',
                cursor: cascadeRunning ? 'not-allowed' : 'pointer',
                display: 'inline-flex',
                alignItems: 'center',
                gap: '8px',
                boxShadow: '0 1px 2px rgba(0,0,0,0.1)'
              }}
            >
              {cascadeRunning ? <MdRefresh size={18} className="spin" /> : <MdPlayArrow size={18} />}
              {cascadeRunning ? 'Executing 7-Stage Cascade...' : 'Ingest Observation & Run Full Cascade'}
            </button>
          </div>

          {/* Active 7-Stage Stepper & Cascade Trace */}
          {latestCascadeResult && (
            <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', marginBottom: '24px', overflow: 'hidden' }}>
              <div style={{ padding: '16px 20px', background: '#f8fafc', borderBottom: '1px solid #e5e7eb', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <span style={{ fontSize: '12px', fontWeight: 'bold', color: '#64748b' }}>EXECUTION TRACE</span>
                  <h3 style={{ margin: '2px 0 0 0', fontSize: '16px', fontWeight: 'bold', color: '#0f172a' }}>
                    Job ID: {latestCascadeResult.job_id} ({latestCascadeResult.total_duration_ms}ms total)
                  </h3>
                </div>
                <div style={{ display: 'flex', gap: '8px' }}>
                  <span style={{ background: '#dcfce7', color: '#15803d', padding: '4px 10px', borderRadius: '999px', fontSize: '12px', fontWeight: 'bold' }}>
                    STATUS: {latestCascadeResult.status}
                  </span>
                </div>
              </div>

              {/* 7-Stage Pipeline Steps */}
              <div style={{ padding: '20px' }}>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                  {latestCascadeResult.stages?.map((stage) => (
                    <div
                      key={stage.stage_id}
                      style={{
                        padding: '14px 16px',
                        borderRadius: '8px',
                        border: '1px solid #e2e8f0',
                        background: '#f8fafc',
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center'
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                        <div
                          style={{
                            width: '28px',
                            height: '28px',
                            borderRadius: '50%',
                            background: '#1d4ed8',
                            color: '#fff',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            fontSize: '12px',
                            fontWeight: 'bold'
                          }}
                        >
                          {stage.stage_id}
                        </div>
                        <div>
                          <div style={{ fontSize: '14px', fontWeight: 'bold', color: '#1e293b' }}>
                            {stage.stage_name}
                          </div>
                          <div style={{ fontSize: '12px', color: '#64748b', marginTop: '2px' }}>
                            {stage.description}
                          </div>
                        </div>
                      </div>

                      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
                        <span style={{ fontSize: '12px', color: '#64748b', fontFamily: 'monospace' }}>
                          {stage.duration_ms} ms
                        </span>
                        <span style={{ background: '#dcfce7', color: '#16a34a', padding: '3px 8px', borderRadius: '4px', fontSize: '11px', fontWeight: 'bold' }}>
                          {stage.status}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>

                {/* Downstream Impacts Summary Banner */}
                {latestCascadeResult.downstream_impacts && (
                  <div style={{ marginTop: '20px', padding: '16px', background: '#eff6ff', borderRadius: '8px', border: '1px solid #bfdbfe' }}>
                    <div style={{ fontSize: '12px', fontWeight: 'bold', color: '#1e40af', textTransform: 'uppercase', marginBottom: '8px' }}>
                      Audited Downstream Impacts & Synchronization
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '12px' }}>
                      <div style={{ background: '#fff', padding: '10px', borderRadius: '6px', border: '1px solid #dbeafe' }}>
                        <div style={{ fontSize: '11px', color: '#64748b' }}>Data Cube Updates</div>
                        <div style={{ fontSize: '14px', fontWeight: 'bold', color: '#1d4ed8', marginTop: '2px' }}>
                          {latestCascadeResult.downstream_impacts.units_updated} Units Extended
                        </div>
                      </div>
                      <div style={{ background: '#fff', padding: '10px', borderRadius: '6px', border: '1px solid #dbeafe' }}>
                        <div style={{ fontSize: '11px', color: '#64748b' }}>Memory Snapshots</div>
                        <div style={{ fontSize: '14px', fontWeight: 'bold', color: '#1d4ed8', marginTop: '2px' }}>
                          +{latestCascadeResult.downstream_impacts.memory_records_added} Records
                        </div>
                      </div>
                      <div style={{ background: '#fff', padding: '10px', borderRadius: '6px', border: '1px solid #dbeafe' }}>
                        <div style={{ fontSize: '11px', color: '#64748b' }}>Hotspot Clusters</div>
                        <div style={{ fontSize: '14px', fontWeight: 'bold', color: '#1d4ed8', marginTop: '2px' }}>
                          {latestCascadeResult.downstream_impacts.hotspots_refreshed} Refreshed
                        </div>
                      </div>
                      <div style={{ background: '#fff', padding: '10px', borderRadius: '6px', border: '1px solid #dbeafe' }}>
                        <div style={{ fontSize: '11px', color: '#64748b' }}>Early Warnings & SMS</div>
                        <div style={{ fontSize: '14px', fontWeight: 'bold', color: '#1d4ed8', marginTop: '2px' }}>
                          {latestCascadeResult.downstream_impacts.new_early_warnings} Alerts ({latestCascadeResult.downstream_impacts.sms_delivered} SMS)
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Lineage Provenance DAG Viewer */}
          {lineageDAG && (
            <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', padding: '24px', marginBottom: '24px', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
                <div>
                  <h3 style={{ margin: 0, fontSize: '18px', fontWeight: 'bold', color: '#111827', display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <MdAccountTree size={20} color="#1d4ed8" /> Audited Lineage DAG & Data Provenance
                  </h3>
                  <p style={{ margin: '4px 0 0 0', color: '#6b7280', fontSize: '13px' }}>
                    Directed Acyclic Graph documenting exact input sources, model versions, transformations, and output triggers.
                  </p>
                </div>
                <span style={{ fontSize: '12px', color: '#64748b' }}>
                  {lineageDAG.nodes?.length} Nodes | {lineageDAG.edges?.length} Directed Provenance Edges
                </span>
              </div>

              {/* Node Cards Grid */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '14px', marginBottom: '20px' }}>
                {lineageDAG.nodes?.map((node) => (
                  <div
                    key={node.node_id}
                    style={{
                      padding: '12px 14px',
                      borderRadius: '6px',
                      border: '1px solid #e2e8f0',
                      background: '#f8fafc'
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                      <span style={{ fontSize: '11px', fontWeight: 'bold', color: '#1d4ed8', textTransform: 'uppercase' }}>
                        {node.node_type}
                      </span>
                      <span style={{ fontSize: '10px', background: '#e2e8f0', color: '#475569', padding: '2px 6px', borderRadius: '4px', fontFamily: 'monospace' }}>
                        {node.node_id}
                      </span>
                    </div>
                    <div style={{ fontSize: '13px', fontWeight: 'bold', color: '#1e293b' }}>
                      {node.name}
                    </div>
                    <div style={{ fontSize: '11px', color: '#64748b', marginTop: '2px' }}>
                      Version: {node.version}
                    </div>
                  </div>
                ))}
              </div>

              {/* Directed Edges List */}
              <div style={{ background: '#f1f5f9', borderRadius: '6px', padding: '14px', border: '1px solid #e2e8f0' }}>
                <div style={{ fontSize: '12px', fontWeight: 'bold', color: '#334155', marginBottom: '8px' }}>
                  Audited Lineage Dependencies:
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px' }}>
                  {lineageDAG.edges?.map((edge, idx) => (
                    <span
                      key={idx}
                      style={{
                        background: '#ffffff',
                        border: '1px solid #cbd5e1',
                        borderRadius: '4px',
                        padding: '4px 8px',
                        fontSize: '11px',
                        color: '#475569',
                        display: 'inline-flex',
                        alignItems: 'center',
                        gap: '4px'
                      }}
                    >
                      <strong style={{ color: '#1e293b' }}>{edge.source_id.replace('NODE-', '')}</strong>
                      <span style={{ color: '#94a3b8' }}>➔ [{edge.relationship}] ➔</span>
                      <strong style={{ color: '#1d4ed8' }}>{edge.target_id.replace('NODE-', '')}</strong>
                    </span>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* Historical Execution Jobs Log */}
          <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', padding: '24px', boxShadow: '0 1px 3px rgba(0,0,0,0.05)' }}>
            <h3 style={{ margin: '0 0 16px 0', fontSize: '18px', fontWeight: 'bold', color: '#111827', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <MdHistory size={20} color="#1d4ed8" /> Cascade Execution Job History
            </h3>

            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
                <thead>
                  <tr style={{ background: '#f8fafc', borderBottom: '2px solid #e2e8f0', textAlign: 'left', color: '#475569' }}>
                    <th style={{ padding: '10px 12px' }}>Job ID</th>
                    <th style={{ padding: '10px 12px' }}>Scene ID</th>
                    <th style={{ padding: '10px 12px' }}>Executed At</th>
                    <th style={{ padding: '10px 12px' }}>Duration</th>
                    <th style={{ padding: '10px 12px' }}>Downstream Impact</th>
                    <th style={{ padding: '10px 12px' }}>Status</th>
                  </tr>
                </thead>
                <tbody>
                  {cascadeJobs?.map((job) => (
                    <tr key={job.job_id} style={{ borderBottom: '1px solid #f1f5f9' }}>
                      <td style={{ padding: '10px 12px', fontWeight: 'bold', color: '#1d4ed8' }}>{job.job_id}</td>
                      <td style={{ padding: '10px 12px', fontFamily: 'monospace', fontSize: '11px', color: '#334155' }}>
                        {job.scene_id}
                      </td>
                      <td style={{ padding: '10px 12px', color: '#64748b' }}>
                        {new Date(job.started_at).toLocaleString()}
                      </td>
                      <td style={{ padding: '10px 12px', fontFamily: 'monospace' }}>
                        {job.total_duration_ms} ms
                      </td>
                      <td style={{ padding: '10px 12px' }}>
                        <span style={{ fontSize: '11px', color: '#0369a1', background: '#e0f2fe', padding: '2px 6px', borderRadius: '4px' }}>
                          +{job.downstream_impacts?.memory_records_added || 0} Mem, {job.downstream_impacts?.hotspots_refreshed || 0} Hotspots, {job.downstream_impacts?.new_early_warnings || 0} Alerts
                        </span>
                      </td>
                      <td style={{ padding: '10px 12px' }}>
                        <span style={{ background: '#dcfce7', color: '#15803d', padding: '2px 8px', borderRadius: '4px', fontSize: '11px', fontWeight: 'bold' }}>
                          {job.status}
                        </span>
                      </td>
                    </tr>
                  ))}
                  {cascadeJobs.length === 0 && (
                    <tr>
                      <td colSpan="6" style={{ textAlign: 'center', padding: '24px', color: '#94a3b8' }}>
                        No cascade executions recorded yet.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DataCube;
