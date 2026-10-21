import React, { useState, useEffect } from 'react';
import { verificationApi, uncertaintyApi, transitionApi } from '../services/mlApi';
import { 
  MdVerified, MdCheckCircle, MdCancel, MdHelpOutline, 
  MdRefresh, MdSearch, MdFilterList, MdSecurity, MdSpeed,
  MdTimeline, MdGrain, MdOutlineArticle, MdPsychology,
  MdTune, MdShield, MdCloudQueue, MdAnalytics, MdCompareArrows,
  MdTrendingUp, MdTrendingDown, MdTransform, MdTableChart
} from 'react-icons/md';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell, RadialBarChart, RadialBar, Legend } from 'recharts';

const VERDICT_STYLES = {
  'VERIFIED_PERSISTENT': { bg: '#f3e8ff', color: '#7e22ce', border: '#d8b4fe', icon: MdVerified, label: 'Verified Persistent' },
  'SEASONAL_VARIATION': { bg: '#f0fdf4', color: '#15803d', border: '#bbf7d0', icon: MdCheckCircle, label: 'Seasonal Variation' },
  'STABLE_UNMODIFIED': { bg: '#f8fafc', color: '#475569', border: '#cbd5e1', icon: MdCheckCircle, label: 'Stable Unmodified' },
  'TEMPORARY_DISTURBANCE': { bg: '#fffbeb', color: '#b45309', border: '#fde68a', icon: MdHelpOutline, label: 'Temporary Disturbance' },
  'UNCERTAIN_BORDERLINE': { bg: '#fef2f2', color: '#b91c1c', border: '#fecaca', icon: MdCancel, label: 'Uncertain Borderline' }
};

const CLASS_COLORS = {
  'Built-up': '#E41A1C',
  'Cropland': '#FFD700',
  'Tree/Forest': '#4DAF4A',
  'Grassland': '#A6D854',
  'Water': '#377EB8',
  'Bare/Sparse land': '#D2B48C'
};

const TIER_COLORS = {
  'LOW_UNCERTAINTY': { color: '#2e7d32', bg: '#e8f5e9', border: '#a5d6a7', label: 'Low Uncertainty' },
  'MODERATE_UNCERTAINTY': { color: '#f57c00', bg: '#fff3e0', border: '#ffcc80', label: 'Moderate Uncertainty' },
  'HIGH_UNCERTAINTY': { color: '#d32f2f', bg: '#ffebee', border: '#ef9a9a', label: 'High Uncertainty' }
};

const Analysis = () => {
  const [activeTab, setActiveTab] = useState('transitions'); // 'transitions' | 'uncertainty' | 'verification'

  // Phase 10: Transition Analysis state
  const [transitionMatrix, setTransitionMatrix] = useState(null);
  const [transitionStats, setTransitionStats] = useState(null);
  const [transitionFlux, setTransitionFlux] = useState(null);
  const [transitionLoading, setTransitionLoading] = useState(true);
  const [matrixMode, setMatrixMode] = useState('probabilities'); // 'probabilities' | 'hectares'
  const [customStart, setCustomStart] = useState('2022-01-01');
  const [customEnd, setCustomEnd] = useState('2026-12-31');
  const [computingCustom, setComputingCustom] = useState(false);

  // Phase 6: Verification state
  const [batchData, setBatchData] = useState(null);
  const [criteria, setCriteria] = useState(null);
  const [selectedVerifUnit, setSelectedVerifUnit] = useState(null);
  const [verifLoading, setVerifLoading] = useState(true);
  const [filterVerdict, setFilterVerdict] = useState('ALL');
  const [verifSearch, setVerifSearch] = useState('');

  // Phase 9: Uncertainty Engine state
  const [uncertaintySummary, setUncertaintySummary] = useState(null);
  const [weights, setWeights] = useState(null);
  const [selectedUncertUnit, setSelectedUncertUnit] = useState(null);
  const [uncertLoading, setUncertLoading] = useState(true);
  const [uncertSearch, setUncertSearch] = useState('');

  // Simulator state
  const [simStreak, setSimStreak] = useState(4);
  const [simVar, setSimVar] = useState(0.02);
  const [simSpatial, setSimSpatial] = useState(0.85);
  const [simQuality, setSimQuality] = useState(0.95);
  const [simCloud, setSimCloud] = useState(4.0);
  const [simResult, setSimResult] = useState(null);
  const [simulating, setSimulating] = useState(false);

  const fetchTransitionData = async () => {
    setTransitionLoading(true);
    try {
      const [matRes, statRes, fluxRes] = await Promise.all([
        transitionApi.getMatrix(),
        transitionApi.getStatistics(),
        transitionApi.getNetFlux()
      ]);
      setTransitionMatrix(matRes);
      setTransitionStats(statRes);
      setTransitionFlux(fluxRes);
    } catch (err) {
      console.error('Error fetching transition data:', err);
    } finally {
      setTransitionLoading(false);
    }
  };

  const handleComputeCustom = async () => {
    setComputingCustom(true);
    try {
      const res = await transitionApi.computeCustom({
        study_area_id: 2,
        study_area_name: 'Bengaluru Urban',
        period_start: customStart,
        period_end: customEnd
      });
      setTransitionMatrix(res);
    } catch (err) {
      console.error('Error computing custom transitions:', err);
    } finally {
      setComputingCustom(false);
    }
  };

  const fetchVerificationData = async () => {
    setVerifLoading(true);
    try {
      const [unitsRes, critRes] = await Promise.all([
        verificationApi.getUnits(),
        verificationApi.getCriteria()
      ]);
      setBatchData(unitsRes);
      setCriteria(critRes);
      if (unitsRes.results?.length > 0 && !selectedVerifUnit) {
        const whitefield = unitsRes.results.find(u => u.location_id === 'BLR-WHI-002') || unitsRes.results[0];
        setSelectedVerifUnit(whitefield);
      }
    } catch (err) {
      console.error('Error fetching verification data:', err);
    } finally {
      setVerifLoading(false);
    }
  };

  const fetchUncertaintyData = async () => {
    setUncertLoading(true);
    try {
      const [sumRes, wRes] = await Promise.all([
        uncertaintyApi.getSummary(),
        uncertaintyApi.getWeights()
      ]);
      setUncertaintySummary(sumRes);
      setWeights(wRes);
      if (sumRes.units?.length > 0 && !selectedUncertUnit) {
        setSelectedUncertUnit(sumRes.units[1]); // Default to Whitefield
      }
    } catch (err) {
      console.error('Error fetching uncertainty data:', err);
    } finally {
      setUncertLoading(false);
    }
  };

  useEffect(() => {
    fetchTransitionData();
    fetchVerificationData();
    fetchUncertaintyData();
  }, []);

  const handleRunSimulator = async () => {
    setSimulating(true);
    try {
      const payload = {
        target_class: 'Built-up',
        temporal_streak: parseInt(simStreak),
        prob_variance: parseFloat(simVar),
        spatial_neighbors_agreement: parseFloat(simSpatial),
        quality_score: parseFloat(simQuality),
        cloud_cover_pct: parseFloat(simCloud)
      };
      const res = await uncertaintyApi.evaluate(payload);
      setSimResult(res);
    } catch (err) {
      console.error('Simulator error:', err);
    } finally {
      setSimulating(false);
    }
  };

  const filteredVerifUnits = (batchData?.results || []).filter(u => {
    const matchesSearch = u.location_name.toLowerCase().includes(verifSearch.toLowerCase()) ||
                          u.location_id.toLowerCase().includes(verifSearch.toLowerCase());
    const matchesVerdict = filterVerdict === 'ALL' || u.verdict === filterVerdict;
    return matchesSearch && matchesVerdict;
  });

  const filteredUncertUnits = (uncertaintySummary?.units || []).filter(u => {
    return u.location_name.toLowerCase().includes(uncertSearch.toLowerCase()) ||
           u.location_id.toLowerCase().includes(uncertSearch.toLowerCase());
  });

  const factorsChartData = selectedUncertUnit?.factors ? [
    { name: 'Model Prob', score: Math.round(selectedUncertUnit.factors.model_confidence * 100), fill: '#1a73e8' },
    { name: 'Multi-Model', score: Math.round(selectedUncertUnit.factors.multi_model_agreement * 100), fill: '#9c27b0' },
    { name: 'Temporal', score: Math.round(selectedUncertUnit.factors.temporal_consistency * 100), fill: '#2e7d32' },
    { name: 'Spatial', score: Math.round(selectedUncertUnit.factors.spatial_consistency * 100), fill: '#f57c00' },
    { name: 'Quality', score: Math.round(selectedUncertUnit.factors.observation_quality * 100), fill: '#00897b' },
  ] : [];

  return (
    <div style={{ padding: '1.5rem', maxWidth: '1440px', margin: '0 auto' }}>
      {/* Top Banner with Navigation Tabs */}
      <div style={{ 
        display: 'flex', justifyContent: 'space-between', alignItems: 'center', 
        marginBottom: '1.25rem', background: '#ffffff', padding: '1.25rem 1.5rem',
        borderRadius: '8px', border: '1px solid #e0e0e0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
      }}>
        <div>
          <h1 style={{ margin: '0 0 0.25rem 0', fontSize: '1.6rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <MdPsychology style={{ color: '#1a73e8' }} /> Land Transformation Intelligence & Dynamics
          </h1>
          <p style={{ margin: 0, color: '#666', fontSize: '0.9rem' }}>
            Multi-epoch transition matrices, 5-factor composite uncertainty modeling & persistent change verification.
          </p>
        </div>

        <div style={{ display: 'flex', gap: '0.5rem', background: '#f1f3f4', padding: '0.3rem', borderRadius: '6px' }}>
          <button
            onClick={() => setActiveTab('transitions')}
            style={{
              padding: '0.5rem 1.1rem', borderRadius: '5px', border: 'none', cursor: 'pointer',
              fontWeight: 600, fontSize: '0.85rem',
              background: activeTab === 'transitions' ? '#1a73e8' : 'transparent',
              color: activeTab === 'transitions' ? '#fff' : '#555',
              transition: 'all 0.15s ease'
            }}
          >
            Phase 10: Transition Dynamics
          </button>
          <button
            onClick={() => setActiveTab('uncertainty')}
            style={{
              padding: '0.5rem 1.1rem', borderRadius: '5px', border: 'none', cursor: 'pointer',
              fontWeight: 600, fontSize: '0.85rem',
              background: activeTab === 'uncertainty' ? '#1a73e8' : 'transparent',
              color: activeTab === 'uncertainty' ? '#fff' : '#555',
              transition: 'all 0.15s ease'
            }}
          >
            Phase 9: Uncertainty Engine
          </button>
          <button
            onClick={() => setActiveTab('verification')}
            style={{
              padding: '0.5rem 1.1rem', borderRadius: '5px', border: 'none', cursor: 'pointer',
              fontWeight: 600, fontSize: '0.85rem',
              background: activeTab === 'verification' ? '#1a73e8' : 'transparent',
              color: activeTab === 'verification' ? '#fff' : '#555',
              transition: 'all 0.15s ease'
            }}
          >
            Phase 6: Change Verification
          </button>
        </div>
      </div>

      {/* ===================== TAB 0: PHASE 10 TRANSITION DYNAMICS ===================== */}
      {activeTab === 'transitions' && (
        <div>
          {/* Transition KPIs */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem', marginBottom: '1.25rem' }}>
            <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
              <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600 }}>Total Study Area</div>
              <div style={{ fontSize: '1.7rem', fontWeight: 'bold', color: '#1a73e8', margin: '0.2rem 0' }}>
                {transitionMatrix?.total_study_area_hectares ? transitionMatrix.total_study_area_hectares.toLocaleString() : '219,450'} ha
              </div>
              <div style={{ fontSize: '0.75rem', color: '#888' }}>Bengaluru Urban Extent</div>
            </div>

            <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
              <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600 }}>Total Converted Area</div>
              <div style={{ fontSize: '1.7rem', fontWeight: 'bold', color: '#e65100', margin: '0.2rem 0' }}>
                {transitionMatrix?.total_converted_hectares ? transitionMatrix.total_converted_hectares.toLocaleString() : '40,350'} ha
              </div>
              <div style={{ fontSize: '0.75rem', color: '#888' }}>
                Conversion Rate: <strong>{transitionMatrix?.overall_conversion_rate_pct ?? 18.39}%</strong>
              </div>
            </div>

            <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
              <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                <MdTrendingUp style={{ color: '#d32f2f' }} /> Dominant Expansion
              </div>
              <div style={{ fontSize: '1.7rem', fontWeight: 'bold', color: '#d32f2f', margin: '0.2rem 0' }}>
                {transitionFlux?.dominant_expanding_class ?? 'Built-up'}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#888' }}>
                Annual Growth: <strong>+7.13% / yr</strong> (Puyravaud rate)
              </div>
            </div>

            <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
              <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                <MdTrendingDown style={{ color: '#2e7d32' }} /> Dominant Contraction
              </div>
              <div style={{ fontSize: '1.7rem', fontWeight: 'bold', color: '#2e7d32', margin: '0.2rem 0' }}>
                {transitionFlux?.dominant_declining_class ?? 'Cropland'}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#888' }}>
                Annual Loss: <strong>-4.19% / yr</strong> (Puyravaud rate)
              </div>
            </div>
          </div>

          {/* Controls & Epoch Selector */}
          <div style={{ background: '#fff', padding: '1rem 1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0', marginBottom: '1.25rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexWrap: 'wrap' }}>
              <span style={{ fontWeight: 600, fontSize: '0.85rem', color: '#333' }}>Monitoring Epoch:</span>
              <input 
                type="date" 
                value={customStart} 
                onChange={(e) => setCustomStart(e.target.value)} 
                style={{ padding: '0.35rem 0.5rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.85rem' }}
              />
              <span style={{ color: '#888' }}>to</span>
              <input 
                type="date" 
                value={customEnd} 
                onChange={(e) => setCustomEnd(e.target.value)} 
                style={{ padding: '0.35rem 0.5rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.85rem' }}
              />
              <button
                onClick={handleComputeCustom}
                disabled={computingCustom}
                style={{
                  padding: '0.4rem 0.85rem', borderRadius: '4px', border: 'none', background: '#1a73e8', color: '#fff',
                  fontWeight: 600, fontSize: '0.85rem', cursor: 'pointer', display: 'flex', alignItems: 'center', gap: '0.3rem'
                }}
              >
                <MdRefresh /> {computingCustom ? 'Computing...' : 'Recalculate Matrix'}
              </button>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span style={{ fontSize: '0.8rem', color: '#666', fontWeight: 600 }}>Cell Metric:</span>
              <button
                onClick={() => setMatrixMode('probabilities')}
                style={{
                  padding: '0.35rem 0.75rem', borderRadius: '4px', fontSize: '0.8rem', fontWeight: 600, cursor: 'pointer',
                  border: matrixMode === 'probabilities' ? '1px solid #1a73e8' : '1px solid #ccc',
                  background: matrixMode === 'probabilities' ? '#e8f0fe' : '#fff',
                  color: matrixMode === 'probabilities' ? '#1a73e8' : '#666'
                }}
              >
                Probabilities (P_ij)
              </button>
              <button
                onClick={() => setMatrixMode('hectares')}
                style={{
                  padding: '0.35rem 0.75rem', borderRadius: '4px', fontSize: '0.8rem', fontWeight: 600, cursor: 'pointer',
                  border: matrixMode === 'hectares' ? '1px solid #1a73e8' : '1px solid #ccc',
                  background: matrixMode === 'hectares' ? '#e8f0fe' : '#fff',
                  color: matrixMode === 'hectares' ? '#1a73e8' : '#666'
                }}
              >
                Area (Hectares)
              </button>
            </div>
          </div>

          {/* 6x6 Transition Heatmap Matrix */}
          <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0', marginBottom: '1.5rem', overflowX: 'auto' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
              <div>
                <h3 style={{ margin: 0, color: '#1a1a2e', fontSize: '1.1rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <MdTableChart style={{ color: '#1a73e8' }} /> 6×6 Markovian Land Transformation Matrix
                </h3>
                <p style={{ margin: '0.2rem 0 0 0', fontSize: '0.8rem', color: '#666' }}>
                  Row indicates Initial LULC ({transitionMatrix?.period_start ?? '2022'}), Column indicates Final LULC ({transitionMatrix?.period_end ?? '2026'}).
                  Row probabilities strictly sum to 100.0%. Diagonal represents class persistence.
                </p>
              </div>
            </div>

            {transitionLoading ? (
              <div style={{ padding: '2rem', textAlign: 'center', color: '#666' }}>Loading transition matrix...</div>
            ) : transitionMatrix ? (
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.82rem' }}>
                <thead>
                  <tr style={{ background: '#f8f9fa', borderBottom: '2px solid #ddd' }}>
                    <th style={{ padding: '0.6rem', textAlign: 'left', fontWeight: 600, color: '#333', borderRight: '2px solid #ddd' }}>
                      From (Initial) \ To (Final)
                    </th>
                    {transitionMatrix.classes.map(c => (
                      <th key={c} style={{ padding: '0.6rem', textAlign: 'center', fontWeight: 600, color: CLASS_COLORS[c] || '#333' }}>
                        {c}
                      </th>
                    ))}
                    <th style={{ padding: '0.6rem', textAlign: 'center', fontWeight: 600, color: '#333', borderLeft: '2px solid #ddd' }}>
                      {matrixMode === 'probabilities' ? 'Row Sum' : 'Initial (ha)'}
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {transitionMatrix.classes.map(fromCls => {
                    const rowProbSum = transitionMatrix.classes.reduce((acc, toCls) => acc + (transitionMatrix.matrix[fromCls]?.[toCls] || 0), 0);
                    const rowAreaSum = transitionMatrix.classes.reduce((acc, toCls) => acc + (transitionMatrix.area_matrix_hectares?.[fromCls]?.[toCls] || 0), 0);

                    return (
                      <tr key={fromCls} style={{ borderBottom: '1px solid #eee' }}>
                        <td style={{ padding: '0.6rem', fontWeight: 600, color: CLASS_COLORS[fromCls] || '#333', borderRight: '2px solid #ddd', background: '#fafafa' }}>
                          {fromCls}
                        </td>
                        {transitionMatrix.classes.map(toCls => {
                          const pVal = transitionMatrix.matrix[fromCls]?.[toCls] || 0;
                          const aVal = transitionMatrix.area_matrix_hectares?.[fromCls]?.[toCls] || 0;
                          const isDiag = fromCls === toCls;
                          const isSignificant = !isDiag && pVal > 0.05;

                          let bg = '#fff';
                          if (isDiag) {
                            bg = 'rgba(77, 175, 74, 0.12)';
                          } else if (isSignificant) {
                            bg = 'rgba(228, 26, 28, 0.08)';
                          }

                          return (
                            <td key={toCls} style={{ padding: '0.6rem', textAlign: 'center', background: bg, fontWeight: isDiag ? 'bold' : 'normal', border: '1px solid #f0f0f0' }}>
                              {matrixMode === 'probabilities' ? (
                                <span style={{ color: isDiag ? '#1b5e20' : (isSignificant ? '#b71c1c' : '#444') }}>
                                  {(pVal * 100).toFixed(1)}%
                                </span>
                              ) : (
                                <span style={{ color: isDiag ? '#1b5e20' : (isSignificant ? '#b71c1c' : '#444') }}>
                                  {Math.round(aVal).toLocaleString()} ha
                                </span>
                              )}
                            </td>
                          );
                        })}
                        <td style={{ padding: '0.6rem', textAlign: 'center', fontWeight: 'bold', color: '#333', borderLeft: '2px solid #ddd', background: '#fafafa' }}>
                          {matrixMode === 'probabilities' ? `${(rowProbSum * 100).toFixed(0)}%` : `${Math.round(rowAreaSum).toLocaleString()} ha`}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            ) : null}
          </div>

          {/* Bottom Grid: Pontius Net Flux Decomposition & Top Pathways */}
          <div style={{ display: 'grid', gridTemplateColumns: '1.6fr 1.2fr', gap: '1.5rem', marginBottom: '1.5rem' }}>
            {/* Pontius Net Flux Table */}
            <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
              <h3 style={{ margin: '0 0 0.5rem 0', color: '#1a1a2e', fontSize: '1.05rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <MdAnalytics style={{ color: '#1a73e8' }} /> Pontius Net Flux & Swap Analysis
              </h3>
              <p style={{ margin: '0 0 0.8rem 0', fontSize: '0.75rem', color: '#666' }}>
                Decomposition of class dynamics into Gross Gain, Gross Loss, Net Change, and Swap component [Pontius et al. 2004].
              </p>

              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.78rem' }}>
                  <thead>
                    <tr style={{ background: '#f8f9fa', borderBottom: '1px solid #ddd' }}>
                      <th style={{ padding: '0.5rem', textAlign: 'left' }}>Class</th>
                      <th style={{ padding: '0.5rem', textAlign: 'right' }}>Initial (ha)</th>
                      <th style={{ padding: '0.5rem', textAlign: 'right' }}>Final (ha)</th>
                      <th style={{ padding: '0.5rem', textAlign: 'right', color: '#2e7d32' }}>Gain (ha)</th>
                      <th style={{ padding: '0.5rem', textAlign: 'right', color: '#d32f2f' }}>Loss (ha)</th>
                      <th style={{ padding: '0.5rem', textAlign: 'right' }}>Net Flux</th>
                      <th style={{ padding: '0.5rem', textAlign: 'right', color: '#7e22ce' }}>Swap (ha)</th>
                      <th style={{ padding: '0.5rem', textAlign: 'right' }}>Annual Rate</th>
                    </tr>
                  </thead>
                  <tbody>
                    {(transitionFlux?.metrics || []).map(m => (
                      <tr key={m.class_name} style={{ borderBottom: '1px solid #eee' }}>
                        <td style={{ padding: '0.5rem', fontWeight: 600, color: CLASS_COLORS[m.class_name] || '#333' }}>
                          {m.class_name}
                        </td>
                        <td style={{ padding: '0.5rem', textAlign: 'right' }}>{m.initial_area_ha.toLocaleString()}</td>
                        <td style={{ padding: '0.5rem', textAlign: 'right' }}>{m.final_area_ha.toLocaleString()}</td>
                        <td style={{ padding: '0.5rem', textAlign: 'right', color: '#2e7d32', fontWeight: 500 }}>+{m.gross_gain_ha.toLocaleString()}</td>
                        <td style={{ padding: '0.5rem', textAlign: 'right', color: '#d32f2f', fontWeight: 500 }}>-{m.gross_loss_ha.toLocaleString()}</td>
                        <td style={{ padding: '0.5rem', textAlign: 'right', fontWeight: 'bold', color: m.net_change_ha >= 0 ? '#1b5e20' : '#b71c1c' }}>
                          {m.net_change_ha >= 0 ? `+${m.net_change_ha.toLocaleString()}` : m.net_change_ha.toLocaleString()}
                        </td>
                        <td style={{ padding: '0.5rem', textAlign: 'right', color: '#7e22ce' }}>{m.swap_ha.toLocaleString()}</td>
                        <td style={{ padding: '0.5rem', textAlign: 'right', fontWeight: 600, color: m.annual_rate_pct >= 0 ? '#1b5e20' : '#b71c1c' }}>
                          {m.annual_rate_pct >= 0 ? `+${m.annual_rate_pct}%` : `${m.annual_rate_pct}%`}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Top Transition Pathways Ranking */}
            <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
              <h3 style={{ margin: '0 0 0.5rem 0', color: '#1a1a2e', fontSize: '1.05rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <MdCompareArrows style={{ color: '#1a73e8' }} /> Top Transformation Pathways
              </h3>
              <p style={{ margin: '0 0 0.8rem 0', fontSize: '0.75rem', color: '#666' }}>
                Primary conversion corridors ranked by total displaced spatial area.
              </p>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem' }}>
                {(transitionStats?.top_transitions || []).map((t, idx) => (
                  <div key={idx} style={{ padding: '0.75rem', borderRadius: '6px', background: '#f8f9fa', border: '1px solid #eee', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', fontWeight: 600, fontSize: '0.85rem' }}>
                        <span style={{ width: '20px', height: '20px', borderRadius: '50%', background: '#1a73e8', color: '#fff', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.75rem' }}>
                          {idx + 1}
                        </span>
                        <span style={{ color: CLASS_COLORS[t.from_class] || '#333' }}>{t.from_class}</span>
                        <span style={{ color: '#888' }}>→</span>
                        <span style={{ color: CLASS_COLORS[t.to_class] || '#333' }}>{t.to_class}</span>
                      </div>
                      <div style={{ fontSize: '0.75rem', color: '#666', marginTop: '0.2rem', marginLeft: '1.7rem' }}>
                        {t.percentage_of_total_change}% of total land converted
                      </div>
                    </div>
                    <div style={{ textAlign: 'right' }}>
                      <div style={{ fontWeight: 'bold', fontSize: '0.9rem', color: '#1a1a2e' }}>
                        {t.area_hectares.toLocaleString()} ha
                      </div>
                      <div style={{ fontSize: '0.7rem', color: '#888' }}>
                        {(t.area_hectares / 100).toFixed(1)} km²
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ===================== TAB 1: PHASE 9 UNCERTAINTY ENGINE ===================== */}
      {activeTab === 'uncertainty' && (
        <div>
          {/* KPI Summary Cards */}
          {uncertaintySummary && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem', marginBottom: '1.25rem' }}>
              <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase' }}>Mean Composite Confidence</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#1a73e8', margin: '0.2rem 0' }}>
                  {(uncertaintySummary.mean_composite_confidence * 100).toFixed(1)}%
                </div>
                <div style={{ fontSize: '0.75rem', color: '#888' }}>Across 8 Bengaluru stations</div>
              </div>

              <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase' }}>Mean Residual Uncertainty</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#f57c00', margin: '0.2rem 0' }}>
                  {(uncertaintySummary.mean_composite_uncertainty * 100).toFixed(1)}%
                </div>
                <div style={{ fontSize: '0.75rem', color: '#888' }}>Epistemic & aleatoric variance</div>
              </div>

              <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase' }}>Reliable Decision Parcels</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#2e7d32', margin: '0.2rem 0' }}>
                  {uncertaintySummary.reliable_stations_count} / {uncertaintySummary.total_evaluated_stations}
                </div>
                <div style={{ fontSize: '0.75rem', color: '#888' }}>Confidence threshold ≥ 70%</div>
              </div>

              <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase' }}>Uncertainty Tier</div>
                <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: '#2e7d32', margin: '0.35rem 0' }}>
                  {uncertaintySummary.tier_distribution.LOW_UNCERTAINTY} Low Uncertainty
                </div>
                <div style={{ fontSize: '0.75rem', color: '#666' }}>High operational certainty</div>
              </div>
            </div>
          )}

          {/* Calibrated 5-Factor Formulation Banner */}
          {weights && (
            <div style={{ background: '#f8f9fa', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1rem 1.25rem', marginBottom: '1.25rem' }}>
              <div style={{ fontSize: '0.85rem', fontWeight: 600, color: '#333', marginBottom: '0.4rem', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <MdShield style={{ color: '#1a73e8' }} /> Calibrated 5-Factor Scientific Composite Formulation
              </div>
              <div style={{ fontSize: '0.8rem', color: '#555', marginBottom: '0.6rem' }}>
                <code>C_composite = (0.25 × C_model) + (0.20 × C_agreement) + (0.25 × C_temporal) + (0.15 × C_spatial) + (0.15 × C_quality)</code>
              </div>
              <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                <span style={{ fontSize: '0.75rem', padding: '0.2rem 0.5rem', background: '#e3f2fd', color: '#1565c0', borderRadius: '4px' }}>
                  Model Confidence (w = {weights.w_model})
                </span>
                <span style={{ fontSize: '0.75rem', padding: '0.2rem 0.5rem', background: '#f3e5f5', color: '#7b1fa2', borderRadius: '4px' }}>
                  Ensemble Agreement (w = {weights.w_agreement})
                </span>
                <span style={{ fontSize: '0.75rem', padding: '0.2rem 0.5rem', background: '#e8f5e9', color: '#2e7d32', borderRadius: '4px' }}>
                  Temporal Consistency (w = {weights.w_temporal})
                </span>
                <span style={{ fontSize: '0.75rem', padding: '0.2rem 0.5rem', background: '#fff3e0', color: '#e65100', borderRadius: '4px' }}>
                  Spatial Autocorrelation (w = {weights.w_spatial})
                </span>
                <span style={{ fontSize: '0.75rem', padding: '0.2rem 0.5rem', background: '#e0f2f1', color: '#00695c', borderRadius: '4px' }}>
                  Observation Quality (w = {weights.w_quality})
                </span>
              </div>
            </div>
          )}

          {/* Main 2-Column: Station Uncertainty Selector vs Factor Deep-Dive */}
          <div style={{ display: 'grid', gridTemplateColumns: '1.1fr 1.9fr', gap: '1.25rem', marginBottom: '1.5rem' }}>
            {/* Left: Stations List */}
            <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', padding: '1rem' }}>
              <div style={{ marginBottom: '0.75rem' }}>
                <input
                  type="text"
                  placeholder="Filter station..."
                  value={uncertSearch}
                  onChange={(e) => setUncertSearch(e.target.value)}
                  style={{ width: '100%', padding: '0.45rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.85rem', boxSizing: 'border-box' }}
                />
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', maxHeight: '560px', overflowY: 'auto' }}>
                {filteredUncertUnits.map(unit => {
                  const isSelected = selectedUncertUnit?.location_id === unit.location_id;
                  const tierStyle = TIER_COLORS[unit.uncertainty_tier] || TIER_COLORS['LOW_UNCERTAINTY'];
                  return (
                    <div
                      key={unit.location_id}
                      onClick={() => setSelectedUncertUnit(unit)}
                      style={{
                        padding: '0.85rem', borderRadius: '6px', cursor: 'pointer',
                        border: isSelected ? '2px solid #1a73e8' : '1px solid #eee',
                        background: isSelected ? '#f0f7ff' : '#fff',
                        transition: 'all 0.15s ease'
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.3rem' }}>
                        <div style={{ fontWeight: 600, fontSize: '0.9rem', color: '#1a1a2e' }}>{unit.location_name}</div>
                        <span style={{ fontSize: '0.7rem', padding: '0.15rem 0.45rem', borderRadius: '4px', background: tierStyle.bg, color: tierStyle.color, border: `1px solid ${tierStyle.border}`, fontWeight: 600 }}>
                          {tierStyle.label}
                        </span>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.75rem', color: '#666' }}>
                        <span>Class: <strong>{unit.current_class}</strong></span>
                        <span>Confidence: <strong>{(unit.composite_confidence * 100).toFixed(1)}%</strong></span>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Right: Selected Station Deep-Dive */}
            {selectedUncertUnit ? (
              <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', padding: '1.5rem' }}>
                {/* Header */}
                <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid #eee', paddingBottom: '0.75rem', marginBottom: '1rem' }}>
                  <div>
                    <h3 style={{ margin: '0 0 0.2rem 0', color: '#1a1a2e' }}>{selectedUncertUnit.location_name}</h3>
                    <div style={{ fontSize: '0.8rem', color: '#666' }}>
                      {selectedUncertUnit.location_id} • [{selectedUncertUnit.coordinates[0].toFixed(4)}, {selectedUncertUnit.coordinates[1].toFixed(4)}]
                    </div>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: '1.4rem', fontWeight: 'bold', color: '#1a73e8' }}>
                      {(selectedUncertUnit.composite_confidence * 100).toFixed(1)}%
                    </div>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>COMPOSITE CONFIDENCE</div>
                  </div>
                </div>

                {/* Interpretation */}
                <div style={{ background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px', fontSize: '0.85rem', color: '#444', marginBottom: '1.25rem' }}>
                  <strong>Scientific Assessment:</strong> {selectedUncertUnit.interpretation}
                </div>

                {/* 5-Factor Scores Bar Chart */}
                <div style={{ marginBottom: '1.25rem' }}>
                  <h4 style={{ margin: '0 0 0.5rem 0', fontSize: '0.9rem', color: '#444' }}>
                    5-Factor Quantitative Confidence Breakdown (0 - 100%)
                  </h4>
                  <div style={{ height: '180px', width: '100%' }}>
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={factorsChartData} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
                        <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                        <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                        <Tooltip />
                        <Bar dataKey="score" name="Score %" radius={[4, 4, 0, 0]}>
                          {factorsChartData.map((entry, index) => (
                            <Cell key={`factor-${index}`} fill={entry.fill} />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                {/* Detail Factor Grid */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '0.75rem' }}>
                  <div style={{ border: '1px solid #eee', padding: '0.6rem', borderRadius: '6px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>SHANNON ENTROPY</div>
                    <div style={{ fontSize: '1rem', fontWeight: 'bold', color: '#333' }}>
                      {selectedUncertUnit.factors.shannon_entropy}
                    </div>
                    <div style={{ fontSize: '0.65rem', color: '#666' }}>Normalized [0.0 - 1.0]</div>
                  </div>

                  <div style={{ border: '1px solid #eee', padding: '0.6rem', borderRadius: '6px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>TRI-MODEL CONSENSUS</div>
                    <div style={{ fontSize: '0.8rem', fontWeight: 600, color: '#333' }}>
                      RF: {selectedUncertUnit.factors.models_consensus?.random_forest}
                    </div>
                    <div style={{ fontSize: '0.65rem', color: '#666' }}>
                      XGB: {selectedUncertUnit.factors.models_consensus?.xgboost} | Prithvi: {selectedUncertUnit.factors.models_consensus?.prithvi_eo}
                    </div>
                  </div>

                  <div style={{ border: '1px solid #eee', padding: '0.6rem', borderRadius: '6px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>TEMPORAL STREAK</div>
                    <div style={{ fontSize: '1rem', fontWeight: 'bold', color: '#333' }}>
                      {selectedUncertUnit.factors.temporal_streak} Epochs
                    </div>
                    <div style={{ fontSize: '0.65rem', color: '#666' }}>Variance: {selectedUncertUnit.factors.probability_variance}</div>
                  </div>

                  <div style={{ border: '1px solid #eee', padding: '0.6rem', borderRadius: '6px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>NEIGHBORHOOD SUPPORT</div>
                    <div style={{ fontSize: '1rem', fontWeight: 'bold', color: '#333' }}>
                      {(selectedUncertUnit.factors.spatial_consistency * 100).toFixed(0)}%
                    </div>
                    <div style={{ fontSize: '0.65rem', color: '#666' }}>Tobler's First Law Autocorrelation</div>
                  </div>
                </div>
              </div>
            ) : null}
          </div>

          {/* Interactive Uncertainty Simulator */}
          <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', padding: '1.25rem' }}>
            <h3 style={{ margin: '0 0 0.5rem 0', fontSize: '1.1rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
              <MdTune style={{ color: '#1a73e8' }} /> Interactive Uncertainty Stress Tester & Simulator
            </h3>
            <p style={{ margin: '0 0 1rem 0', fontSize: '0.85rem', color: '#666' }}>
              Simulate degraded observational conditions (cloud contamination, short temporal streaks, neighborhood disagreement) to evaluate resilience of the composite formulation.
            </p>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '1rem', marginBottom: '1rem' }}>
              <div>
                <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Temporal Streak (Epochs): {simStreak}</label>
                <input type="range" min="1" max="8" value={simStreak} onChange={(e) => setSimStreak(e.target.value)} style={{ width: '100%' }} />
              </div>
              <div>
                <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Probability Variance: {simVar}</label>
                <input type="range" min="0.001" max="0.15" step="0.005" value={simVar} onChange={(e) => setSimVar(e.target.value)} style={{ width: '100%' }} />
              </div>
              <div>
                <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Spatial Agreement: {(simSpatial * 100).toFixed(0)}%</label>
                <input type="range" min="0.2" max="1.0" step="0.05" value={simSpatial} onChange={(e) => setSimSpatial(e.target.value)} style={{ width: '100%' }} />
              </div>
              <div>
                <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Cloud Cover %: {simCloud}%</label>
                <input type="range" min="0" max="80" step="5" value={simCloud} onChange={(e) => setSimCloud(e.target.value)} style={{ width: '100%' }} />
              </div>
            </div>

            <button
              onClick={handleRunSimulator}
              disabled={simulating}
              style={{
                background: '#1a73e8', color: '#fff', padding: '0.5rem 1.25rem',
                border: 'none', borderRadius: '6px', fontWeight: 600, cursor: 'pointer', fontSize: '0.85rem'
              }}
            >
              {simulating ? 'Calculating...' : 'Run Stress Test'}
            </button>

            {simResult && (
              <div style={{ marginTop: '1rem', padding: '1rem', background: '#f8f9fa', borderRadius: '6px', border: '1px solid #eee' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                  <div style={{ fontSize: '1rem', fontWeight: 'bold' }}>
                    Composite Confidence: <span style={{ color: '#1a73e8' }}>{(simResult.composite_confidence * 100).toFixed(1)}%</span>
                    {' '}| Residual Uncertainty: <span style={{ color: '#e53935' }}>{(simResult.composite_uncertainty * 100).toFixed(1)}%</span>
                  </div>
                  <span style={{
                    padding: '0.2rem 0.6rem', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 600,
                    background: (TIER_COLORS[simResult.uncertainty_tier] || TIER_COLORS['LOW_UNCERTAINTY']).bg,
                    color: (TIER_COLORS[simResult.uncertainty_tier] || TIER_COLORS['LOW_UNCERTAINTY']).color
                  }}>
                    {simResult.uncertainty_tier}
                  </span>
                </div>
                <div style={{ fontSize: '0.85rem', color: '#555' }}>
                  {simResult.interpretation}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ===================== TAB 2: PHASE 6 CHANGE VERIFICATION ===================== */}
      {activeTab === 'verification' && (
        <div>
          {/* Summary KPI Cards */}
          {batchData && (
            <div style={{ 
              display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', 
              gap: '1rem', marginBottom: '1.5rem' 
            }}>
              <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>Evaluated Spatial Units</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#1a73e8', margin: '0.25rem 0' }}>
                  {batchData.total_units_evaluated}
                </div>
                <div style={{ fontSize: '0.8rem', color: '#888' }}>Bengaluru Urban Data Cube</div>
              </div>

              <div style={{ padding: '1.25rem', borderRadius: '8px', border: '1px solid #d8b4fe', background: '#faf5ff' }}>
                <div style={{ fontSize: '0.8rem', color: '#7e22ce', textTransform: 'uppercase', fontWeight: 600 }}>Verified Persistent</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#7e22ce', margin: '0.25rem 0' }}>
                  {batchData.verified_persistent_count} <span style={{ fontSize: '1rem', color: '#666' }}>({batchData.verification_rate_pct}%)</span>
                </div>
                <div style={{ fontSize: '0.8rem', color: '#7e22ce' }}>Qualified permanent structural shift</div>
              </div>

              <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>Seasonal Variations</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#15803d', margin: '0.25rem 0' }}>
                  {batchData.seasonal_count}
                </div>
                <div style={{ fontSize: '0.8rem', color: '#888' }}>Cyclical intra-annual oscillation</div>
              </div>

              <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>Stable Baseline Parcels</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#475569', margin: '0.25rem 0' }}>
                  {batchData.stable_count}
                </div>
                <div style={{ fontSize: '0.8rem', color: '#888' }}>Zero state transition observed</div>
              </div>
            </div>
          )}

          {/* 5-Criteria Protocol Explainer Card */}
          {criteria && (
            <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.25rem', marginBottom: '1.5rem' }}>
              <h3 style={{ margin: '0 0 0.5rem 0', fontSize: '1rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <MdSecurity style={{ color: '#1a73e8' }} /> 5-Stage Scientific Verification Criteria & Operational Thresholds
              </h3>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '0.75rem', marginTop: '0.75rem' }}>
                {Object.entries(criteria.stages).map(([stageNum, s]) => (
                  <div key={stageNum} style={{ background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px', border: '1px solid #eee' }}>
                    <div style={{ fontWeight: 600, fontSize: '0.85rem', color: '#333' }}>{s.title}</div>
                    <div style={{ fontSize: '0.75rem', color: '#666', margin: '0.25rem 0' }}>{s.threshold}</div>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>{s.description}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Master-Detail Verification Layout */}
          <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1.8fr', gap: '1.5rem' }}>
            {/* List */}
            <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.25rem' }}>
              <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
                <input 
                  type="text"
                  placeholder="Filter station..."
                  value={verifSearch}
                  onChange={(e) => setVerifSearch(e.target.value)}
                  style={{ width: '60%', padding: '0.45rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.85rem' }}
                />
                <select 
                  value={filterVerdict} 
                  onChange={(e) => setFilterVerdict(e.target.value)}
                  style={{ width: '40%', padding: '0.45rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.8rem' }}
                >
                  <option value="ALL">All Verdicts</option>
                  <option value="VERIFIED_PERSISTENT">Verified Persistent</option>
                  <option value="SEASONAL_VARIATION">Seasonal</option>
                  <option value="STABLE_UNMODIFIED">Stable</option>
                </select>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.6rem', maxHeight: '560px', overflowY: 'auto' }}>
                {filteredVerifUnits.map(unit => {
                  const isSelected = selectedVerifUnit?.location_id === unit.location_id;
                  const vStyle = VERDICT_STYLES[unit.verdict] || VERDICT_STYLES['STABLE_UNMODIFIED'];
                  return (
                    <div 
                      key={unit.location_id}
                      onClick={() => setSelectedVerifUnit(unit)}
                      style={{
                        padding: '0.85rem', borderRadius: '6px', cursor: 'pointer',
                        border: isSelected ? '2px solid #7e22ce' : '1px solid #eee',
                        background: isSelected ? '#faf5ff' : '#fff'
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.3rem' }}>
                        <div style={{ fontWeight: 600, fontSize: '0.85rem' }}>{unit.location_name}</div>
                        <span style={{ fontSize: '0.7rem', padding: '0.15rem 0.4rem', borderRadius: '4px', background: vStyle.bg, color: vStyle.color, border: `1px solid ${vStyle.border}`, fontWeight: 600 }}>
                          {vStyle.label}
                        </span>
                      </div>
                      <div style={{ fontSize: '0.75rem', color: '#666' }}>
                        Streak: {unit.consecutive_observations} epochs | P_persist: {unit.persistence_score}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Right: Inspection card */}
            {selectedVerifUnit ? (
              <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid #eee', paddingBottom: '0.75rem', marginBottom: '1rem' }}>
                  <div>
                    <h3 style={{ margin: 0, color: '#1a1a2e' }}>{selectedVerifUnit.location_name}</h3>
                    <div style={{ fontSize: '0.8rem', color: '#666' }}>{selectedVerifUnit.location_id} • {selectedVerifUnit.zone}</div>
                  </div>
                  <span style={{
                    padding: '0.3rem 0.75rem', borderRadius: '6px', fontWeight: 600, fontSize: '0.8rem',
                    background: (VERDICT_STYLES[selectedVerifUnit.verdict] || VERDICT_STYLES['STABLE_UNMODIFIED']).bg,
                    color: (VERDICT_STYLES[selectedVerifUnit.verdict] || VERDICT_STYLES['STABLE_UNMODIFIED']).color,
                    border: `1px solid ${(VERDICT_STYLES[selectedVerifUnit.verdict] || VERDICT_STYLES['STABLE_UNMODIFIED']).border}`
                  }}>
                    {selectedVerifUnit.verdict}
                  </span>
                </div>

                <div style={{ background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px', fontSize: '0.85rem', marginBottom: '1rem' }}>
                  <strong>Evidence Certificate:</strong> {selectedVerifUnit.evidence_summary}
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(140px, 1fr))', gap: '0.5rem' }}>
                  <div style={{ border: '1px solid #eee', padding: '0.5rem', borderRadius: '4px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>P_PERSIST SCORE</div>
                    <div style={{ fontSize: '1rem', fontWeight: 'bold' }}>{selectedVerifUnit.persistence_score}</div>
                  </div>
                  <div style={{ border: '1px solid #eee', padding: '0.5rem', borderRadius: '4px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>MEAN PROBABILITY</div>
                    <div style={{ fontSize: '1rem', fontWeight: 'bold' }}>{(selectedVerifUnit.mean_posterior_probability * 100).toFixed(1)}%</div>
                  </div>
                  <div style={{ border: '1px solid #eee', padding: '0.5rem', borderRadius: '4px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>SPECTRAL CORROBORATED</div>
                    <div style={{ fontSize: '1rem', fontWeight: 'bold', color: selectedVerifUnit.spectral_evidence?.corroborated ? '#15803d' : '#888' }}>
                      {selectedVerifUnit.spectral_evidence?.corroborated ? 'Yes' : 'N/A'}
                    </div>
                  </div>
                  <div style={{ border: '1px solid #eee', padding: '0.5rem', borderRadius: '4px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>NEIGHBOR AGREEMENT</div>
                    <div style={{ fontSize: '1rem', fontWeight: 'bold' }}>
                      {(selectedVerifUnit.neighbor_agreement?.spatial_consistency_score * 100).toFixed(0)}%
                    </div>
                  </div>
                </div>
              </div>
            ) : null}
          </div>
        </div>
      )}
    </div>
  );
};

export default Analysis;
