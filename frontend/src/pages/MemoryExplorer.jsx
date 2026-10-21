import React, { useState, useEffect } from 'react';
import { memoryApi } from '../services/mlApi';
import { 
  MdMemory, MdTimeline, MdHistory, MdLocationOn, 
  MdRadar, MdAddCircleOutline, MdRefresh, MdClose,
  MdCheckCircle, MdWarning, MdSecurity, MdInfoOutline
} from 'react-icons/md';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, Cell } from 'recharts';

const CLASS_COLORS = {
  'Built-up': '#E41A1C',
  'Cropland': '#FFD700',
  'Tree/Forest': '#4DAF4A',
  'Grassland': '#A6D854',
  'Water': '#377EB8',
  'Bare/Sparse land': '#D2B48C'
};

const STATIONS = [
  { id: 'BLR-DEV-001', name: 'Devanahalli / Airport Expansion Corridor' },
  { id: 'BLR-WHI-002', name: 'Whitefield / ITPL Outskirts' },
  { id: 'BLR-SAR-003', name: 'Sarjapur / Dommasandra Transition Zone' },
  { id: 'BLR-ELC-004', name: 'Electronic City / Hebbagodi Border' },
  { id: 'BLR-KEN-005', name: 'Kengeri / Mysore Road Fringe' },
  { id: 'BLR-YEL-006', name: 'Yelahanka / Avalahalli Lake Basin' },
  { id: 'BLR-BEL-007', name: 'Bellandur-Varthur Wetland Buffer' },
  { id: 'BLR-HES-008', name: 'Hessarghatta Grassland / Rural Fringe' }
];

const MemoryExplorer = () => {
  const [stats, setStats] = useState(null);
  const [selectedStationId, setSelectedStationId] = useState('BLR-WHI-002');
  const [unitTimeline, setUnitTimeline] = useState(null);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');

  // Append Record Modal
  const [showAppendModal, setShowAppendModal] = useState(false);
  const [appendDate, setAppendDate] = useState('2027-11-20');
  const [appendClass, setAppendClass] = useState('Built-up');
  const [appendConf, setAppendConf] = useState(0.92);
  const [appendQuality, setAppendQuality] = useState(0.96);
  const [appendMessage, setAppendMessage] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const fetchStats = async () => {
    try {
      const data = await memoryApi.getStats();
      setStats(data);
    } catch (err) {
      console.error('Failed to fetch memory stats:', err);
    }
  };

  const fetchUnit = async (locId) => {
    setLoading(true);
    try {
      const data = await memoryApi.getUnitTimeline(locId);
      setUnitTimeline(data);
    } catch (err) {
      console.error(`Failed to fetch memory for ${locId}:`, err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
  }, []);

  useEffect(() => {
    if (selectedStationId) {
      fetchUnit(selectedStationId);
    }
  }, [selectedStationId]);

  const handleAppendRecord = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setAppendMessage(null);
    try {
      const payload = {
        location_id: selectedStationId,
        coordinates: unitTimeline.coordinates,
        observation_date: appendDate,
        lulc_class: appendClass,
        quality_score: parseFloat(appendQuality),
        confidence: parseFloat(appendConf),
        source: 'sentinel2',
        probabilities: { [appendClass]: parseFloat(appendConf) }
      };
      const res = await memoryApi.appendRecord(payload);
      setAppendMessage({ type: 'success', text: `Successfully appended observation #${res.id} for ${appendDate} (${appendClass})!` });
      await fetchUnit(selectedStationId);
      await fetchStats();
      setTimeout(() => setShowAppendModal(false), 1500);
    } catch (err) {
      const errDetail = err.response?.data?.detail || err.message;
      setAppendMessage({ type: 'error', text: `Append Rejected: ${errDetail}` });
    } finally {
      setSubmitting(false);
    }
  };

  const prevalenceChartData = unitTimeline?.class_prevalence ? 
    Object.entries(unitTimeline.class_prevalence).map(([cls, pct]) => ({
      class: cls,
      percentage: pct,
      fill: CLASS_COLORS[cls] || '#888'
    })) : [];

  return (
    <div style={{ padding: '1.5rem', maxWidth: '1440px', margin: '0 auto' }}>
      {/* Top Banner */}
      <div style={{ 
        display: 'flex', justifyContent: 'space-between', alignItems: 'center', 
        marginBottom: '1.25rem', background: '#ffffff', padding: '1.25rem 1.5rem',
        borderRadius: '8px', border: '1px solid #e0e0e0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
      }}>
        <div>
          <h1 style={{ margin: '0 0 0.25rem 0', fontSize: '1.6rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <MdMemory style={{ color: '#1a73e8' }} /> Phase 8: Land Transformation Memory
          </h1>
          <p style={{ margin: 0, color: '#666', fontSize: '0.9rem' }}>
            Append-only historical observation ledger preserving multi-temporal land states, trajectories, and topological neighborhood context.
          </p>
        </div>
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <button
            onClick={() => setShowAppendModal(true)}
            style={{
              display: 'flex', alignItems: 'center', gap: '0.4rem', padding: '0.5rem 1rem',
              borderRadius: '6px', border: 'none', background: '#1a73e8', color: '#fff',
              fontSize: '0.85rem', fontWeight: 600, cursor: 'pointer'
            }}
          >
            <MdAddCircleOutline /> Append Observation Epoch
          </button>
          <button
            onClick={() => { fetchStats(); fetchUnit(selectedStationId); }}
            style={{
              display: 'flex', alignItems: 'center', gap: '0.4rem', padding: '0.5rem 0.85rem',
              borderRadius: '6px', border: '1px solid #ccc', background: '#fff',
              fontSize: '0.85rem', cursor: 'pointer'
            }}
          >
            <MdRefresh /> Refresh
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      {stats && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem', marginBottom: '1.25rem' }}>
          <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
            <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase' }}>Historical Observations</div>
            <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#1a73e8', margin: '0.2rem 0' }}>
              {stats.total_records}
            </div>
            <div style={{ fontSize: '0.75rem', color: '#888' }}>Immutable ledger entries</div>
          </div>

          <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
            <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase' }}>Monitored Stations</div>
            <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#2e7d32', margin: '0.2rem 0' }}>
              {stats.unique_locations}
            </div>
            <div style={{ fontSize: '0.75rem', color: '#888' }}>Bengaluru Urban gradient</div>
          </div>

          <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
            <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase' }}>Temporal Baseline</div>
            <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: '#7b1fa2', margin: '0.35rem 0' }}>
              {stats.date_range.earliest.slice(0, 4)} → {stats.date_range.latest.slice(0, 4)}
            </div>
            <div style={{ fontSize: '0.75rem', color: '#888' }}>{stats.date_range.earliest} to {stats.date_range.latest}</div>
          </div>

          <div style={{ background: '#fff', padding: '1.1rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
            <div style={{ fontSize: '0.75rem', color: '#666', textTransform: 'uppercase' }}>Transitions Logged</div>
            <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#e53935', margin: '0.2rem 0' }}>
              {stats.total_transitions_logged}
            </div>
            <div style={{ fontSize: '0.75rem', color: '#888' }}>Cumulative state switches</div>
          </div>
        </div>
      )}

      {/* Main 2-Column Layout */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2.4fr', gap: '1.25rem' }}>
        {/* Left Column: Station Selector */}
        <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', padding: '1rem' }}>
          <div style={{ marginBottom: '0.75rem' }}>
            <input
              type="text"
              placeholder="Search monitoring station..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{ width: '100%', padding: '0.45rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.85rem', boxSizing: 'border-box' }}
            />
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', maxHeight: '680px', overflowY: 'auto' }}>
            {STATIONS
              .filter(s => s.name.toLowerCase().includes(searchTerm.toLowerCase()) || s.id.toLowerCase().includes(searchTerm.toLowerCase()))
              .map(station => {
                const isSelected = selectedStationId === station.id;
                return (
                  <div
                    key={station.id}
                    onClick={() => setSelectedStationId(station.id)}
                    style={{
                      padding: '0.75rem', borderRadius: '6px', cursor: 'pointer',
                      border: isSelected ? '2px solid #1a73e8' : '1px solid #eee',
                      background: isSelected ? '#f0f7ff' : '#fff',
                      transition: 'all 0.15s ease'
                    }}
                  >
                    <div style={{ fontWeight: 600, fontSize: '0.85rem', color: '#1a1a2e' }}>{station.name}</div>
                    <div style={{ fontSize: '0.75rem', color: '#666', marginTop: '0.2rem' }}>{station.id}</div>
                  </div>
                );
              })}
          </div>
        </div>

        {/* Right Column: Station Memory Inspector */}
        {unitTimeline ? (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
            {/* Unit Header Card */}
            <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', padding: '1.25rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
                <div>
                  <div style={{ fontSize: '0.8rem', color: '#888' }}>SPATIAL MEMORY PROFILE</div>
                  <h2 style={{ margin: '0.2rem 0 0.4rem 0', fontSize: '1.35rem', color: '#1a1a2e' }}>
                    {unitTimeline.location_name}
                  </h2>
                  <div style={{ fontSize: '0.8rem', color: '#666', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                    <MdLocationOn style={{ color: '#1a73e8' }} />
                    [{unitTimeline.coordinates[0].toFixed(4)}, {unitTimeline.coordinates[1].toFixed(4)}] • {unitTimeline.study_area_name} • Zone: {unitTimeline.zone}
                  </div>
                </div>

                <div style={{ textAlign: 'right' }}>
                  <span style={{
                    fontSize: '0.75rem', fontWeight: 600, textTransform: 'uppercase',
                    padding: '0.25rem 0.6rem', borderRadius: '12px',
                    background: unitTimeline.is_transformed ? '#fbe9e7' : '#e8f5e9',
                    color: unitTimeline.is_transformed ? '#d32f2f' : '#2e7d32'
                  }}>
                    {unitTimeline.is_transformed ? 'Structural Transformation' : 'Stable Ecology'}
                  </span>
                  <div style={{ fontSize: '0.75rem', color: '#666', marginTop: '0.3rem' }}>
                    Streak: <strong>{unitTimeline.persistence_days} days</strong> in current class
                  </div>
                </div>
              </div>

              {/* Trajectory Sequence */}
              <div style={{ marginTop: '1rem', background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px' }}>
                <div style={{ fontSize: '0.75rem', color: '#666', marginBottom: '0.4rem', textTransform: 'uppercase' }}>
                  Temporal Trajectory Transition Path ({unitTimeline.total_observations} observations)
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem', flexWrap: 'wrap' }}>
                  {unitTimeline.trajectory.map((cls, idx) => (
                    <React.Fragment key={idx}>
                      <span style={{
                        fontSize: '0.75rem', padding: '0.2rem 0.45rem', borderRadius: '4px',
                        background: CLASS_COLORS[cls] || '#999', color: '#fff', fontWeight: 600
                      }}>
                        {cls}
                      </span>
                      {idx < unitTimeline.trajectory.length - 1 && <span style={{ color: '#bbb' }}>→</span>}
                    </React.Fragment>
                  ))}
                </div>
              </div>
            </div>

            {/* Middle Grid: Lifetime Prevalence Chart & Topological Neighbors */}
            <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '1.25rem' }}>
              {/* Class Prevalence */}
              <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', padding: '1.25rem' }}>
                <h4 style={{ margin: '0 0 0.75rem 0', fontSize: '0.95rem', color: '#444' }}>
                  Lifetime Class Prevalence Breakdown (%)
                </h4>
                <div style={{ height: '180px', width: '100%' }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={prevalenceChartData} layout="vertical" margin={{ top: 5, right: 30, left: 40, bottom: 5 }}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
                      <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 10 }} />
                      <YAxis dataKey="class" type="category" tick={{ fontSize: 10 }} width={80} />
                      <Tooltip />
                      <Bar dataKey="percentage" name="Prevalence %" radius={[0, 4, 4, 0]}>
                        {prevalenceChartData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.fill} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Topological Neighbors */}
              <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', padding: '1.25rem' }}>
                <h4 style={{ margin: '0 0 0.5rem 0', fontSize: '0.95rem', color: '#444', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  <MdRadar style={{ color: '#1a73e8' }} /> Topological Neighbors ({unitTimeline.neighboring_events.length})
                </h4>
                <div style={{ fontSize: '0.75rem', color: '#888', marginBottom: '0.5rem' }}>Within 30 km search radius</div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', maxHeight: '160px', overflowY: 'auto' }}>
                  {unitTimeline.neighboring_events.length > 0 ? (
                    unitTimeline.neighboring_events.map((nb, idx) => (
                      <div key={idx} style={{ padding: '0.45rem', background: '#f8f9fa', borderRadius: '4px', border: '1px solid #eee', fontSize: '0.75rem' }}>
                        <div style={{ display: 'flex', justifyContent: 'space-between', fontWeight: 600 }}>
                          <span style={{ color: '#1a73e8', fontFamily: 'monospace' }}>{nb.event_code}</span>
                          <span style={{ color: '#555' }}>{nb.distance_km} km ({nb.direction})</span>
                        </div>
                        <div style={{ color: '#666', marginTop: '0.15rem' }}>{nb.transition} • Sev: {(nb.severity * 100).toFixed(0)}%</div>
                      </div>
                    ))
                  ) : (
                    <div style={{ color: '#888', fontSize: '0.8rem', padding: '1rem', textAlign: 'center' }}>No neighboring transformation events within 30 km.</div>
                  )}
                </div>
              </div>
            </div>

            {/* Complete Chronological Observation Ledger Table */}
            <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', overflow: 'hidden' }}>
              <div style={{ padding: '0.75rem 1.25rem', background: '#f8f9fa', borderBottom: '1px solid #eee', fontWeight: 600, fontSize: '0.9rem', color: '#444' }}>
                Immutable Historical Observation Ledger ({unitTimeline.timeline.length} epochs)
              </div>
              <div style={{ maxHeight: '360px', overflowY: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.8rem', textAlign: 'left' }}>
                  <thead style={{ background: '#fcfcfc', borderBottom: '1px solid #eee' }}>
                    <tr>
                      <th style={{ padding: '0.55rem 0.75rem' }}>Observation Date</th>
                      <th style={{ padding: '0.55rem 0.75rem' }}>Season</th>
                      <th style={{ padding: '0.55rem 0.75rem' }}>LULC State</th>
                      <th style={{ padding: '0.55rem 0.75rem' }}>Confidence</th>
                      <th style={{ padding: '0.55rem 0.75rem' }}>Quality</th>
                      <th style={{ padding: '0.55rem 0.75rem' }}>Spectral Indices (NDVI / NDBI)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {unitTimeline.timeline.map((step, idx) => (
                      <tr key={idx} style={{ borderBottom: '1px solid #f5f5f5' }}>
                        <td style={{ padding: '0.55rem 0.75rem', fontWeight: 600, fontFamily: 'monospace' }}>{step.date}</td>
                        <td style={{ padding: '0.55rem 0.75rem', textTransform: 'capitalize', color: '#666' }}>{step.season.replace('_', ' ')}</td>
                        <td style={{ padding: '0.55rem 0.75rem' }}>
                          <span style={{
                            padding: '0.15rem 0.45rem', borderRadius: '3px',
                            background: CLASS_COLORS[step.lulc_class] || '#999', color: '#fff', fontWeight: 600
                          }}>
                            {step.lulc_class}
                          </span>
                        </td>
                        <td style={{ padding: '0.55rem 0.75rem', color: '#333' }}>{(step.confidence * 100).toFixed(1)}%</td>
                        <td style={{ padding: '0.55rem 0.75rem', color: '#333' }}>{(step.quality_score * 100).toFixed(0)}%</td>
                        <td style={{ padding: '0.55rem 0.75rem', color: '#666', fontFamily: 'monospace' }}>
                          NDVI: {step.spectral_indices?.ndvi ?? 'N/A'} | NDBI: {step.spectral_indices?.ndbi ?? 'N/A'}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        ) : (
          <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', padding: '3rem', textAlign: 'center', color: '#888' }}>
            <MdTimeline size={40} style={{ color: '#ccc', marginBottom: '0.5rem' }} />
            <div>Select a monitoring station on the left to inspect historical memory.</div>
          </div>
        )}
      </div>

      {/* Modal: Append Record */}
      {showAppendModal && (
        <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000 }}>
          <div style={{ background: '#fff', width: '480px', borderRadius: '8px', padding: '1.5rem', boxShadow: '0 4px 20px rgba(0,0,0,0.2)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', borderBottom: '1px solid #eee', paddingBottom: '0.5rem' }}>
              <h3 style={{ margin: 0, fontSize: '1.2rem', color: '#1a1a2e' }}>Append Historical Observation</h3>
              <button onClick={() => setShowAppendModal(false)} style={{ background: 'none', border: 'none', cursor: 'pointer', fontSize: '1.2rem' }}><MdClose /></button>
            </div>

            <div style={{ background: '#f8f9fa', padding: '0.6rem 0.8rem', borderRadius: '6px', fontSize: '0.8rem', color: '#555', marginBottom: '1rem' }}>
              Appending to: <strong>{unitTimeline?.location_name}</strong> ({selectedStationId})<br />
              <em>Note: Provenance policy strictly rejects overwriting any existing date.</em>
            </div>

            <form onSubmit={handleAppendRecord} style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              <div>
                <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Observation Date (YYYY-MM-DD):</label>
                <input type="date" value={appendDate} onChange={(e) => setAppendDate(e.target.value)} required style={{ width: '100%', padding: '0.4rem', borderRadius: '4px', border: '1px solid #ccc' }} />
              </div>

              <div>
                <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>LULC Class:</label>
                <select value={appendClass} onChange={(e) => setAppendClass(e.target.value)} style={{ width: '100%', padding: '0.4rem', borderRadius: '4px', border: '1px solid #ccc' }}>
                  {Object.keys(CLASS_COLORS).map(c => <option key={c} value={c}>{c}</option>)}
                </select>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                <div>
                  <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Confidence (0-1):</label>
                  <input type="number" step="0.01" min="0" max="1" value={appendConf} onChange={(e) => setAppendConf(e.target.value)} style={{ width: '100%', padding: '0.4rem', borderRadius: '4px', border: '1px solid #ccc' }} />
                </div>
                <div>
                  <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Quality Score (0-1):</label>
                  <input type="number" step="0.01" min="0" max="1" value={appendQuality} onChange={(e) => setAppendQuality(e.target.value)} style={{ width: '100%', padding: '0.4rem', borderRadius: '4px', border: '1px solid #ccc' }} />
                </div>
              </div>

              {appendMessage && (
                <div style={{
                  padding: '0.6rem', borderRadius: '4px', fontSize: '0.8rem',
                  background: appendMessage.type === 'success' ? '#e8f5e9' : '#ffebee',
                  color: appendMessage.type === 'success' ? '#2e7d32' : '#c62828'
                }}>
                  {appendMessage.text}
                </div>
              )}

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.5rem', marginTop: '0.5rem' }}>
                <button type="button" onClick={() => setShowAppendModal(false)} style={{ padding: '0.5rem 1rem', background: '#eee', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>Cancel</button>
                <button type="submit" disabled={submitting} style={{ padding: '0.5rem 1.25rem', background: '#1a73e8', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 600 }}>
                  {submitting ? 'Appending...' : 'Append Record'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default MemoryExplorer;
