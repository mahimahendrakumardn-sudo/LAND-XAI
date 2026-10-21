import React, { useState, useEffect } from 'react';
import { changeApi, eventsApi } from '../services/mlApi';
import { 
  MdTimeline, MdCompareArrows, MdSearch, MdRefresh, 
  MdFileDownload, MdAddCircleOutline, MdAutoMode, MdClose,
  MdLocationOn, MdCheckCircle, MdInfoOutline, MdWarning
} from 'react-icons/md';
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, Legend } from 'recharts';

const CLASS_COLORS = {
  'Built-up': '#E41A1C',
  'Cropland': '#FFD700',
  'Tree/Forest': '#4DAF4A',
  'Grassland': '#A6D854',
  'Water': '#377EB8',
  'Bare/Sparse land': '#D2B48C'
};

const TYPE_COLORS = {
  'sudden': '#EA4335',
  'gradual': '#FBBC04',
  'seasonal': '#34A853',
  'persistent': '#7B1FA2',
  'anomalous': '#70757A'
};

const Events = () => {
  const [activeTab, setActiveTab] = useState('events'); // 'events' | 'trajectories'

  // Phase 7: Events Registry State
  const [events, setEvents] = useState([]);
  const [eventSummary, setEventSummary] = useState(null);
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [eventsLoading, setEventsLoading] = useState(true);
  const [eventSearch, setEventSearch] = useState('');
  const [eventChangeType, setEventChangeType] = useState('ALL');
  const [eventPersistence, setEventPersistence] = useState('ALL');
  const [minSeverity, setMinSeverity] = useState(0.0);
  const [generatingEvents, setGeneratingEvents] = useState(false);
  const [genMessage, setGenMessage] = useState(null);

  // Manual Event Creation Modal
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newLocId, setNewLocId] = useState('TEST-LOC-01');
  const [newLocName, setNewLocName] = useState('Bengaluru Outskirts Parcel');
  const [newPrevClass, setNewPrevClass] = useState('Cropland');
  const [newCurrClass, setNewCurrClass] = useState('Built-up');
  const [newLon, setNewLon] = useState(77.65);
  const [newLat, setNewLat] = useState(12.92);
  const [newConfidence, setNewConfidence] = useState(0.88);
  const [newSeverity, setNewSeverity] = useState(0.75);
  const [newAreaHa, setNewAreaHa] = useState(25.0);

  // Phase 5: Trajectories State
  const [trajectories, setTrajectories] = useState([]);
  const [changeSummary, setChangeSummary] = useState(null);
  const [selectedUnit, setSelectedUnit] = useState(null);
  const [trajLoading, setTrajLoading] = useState(true);
  const [trajSearch, setTrajSearch] = useState('');
  const [trajFilterType, setTrajFilterType] = useState('ALL');

  // Pairwise simulator state
  const [showPairwiseModal, setShowPairwiseModal] = useState(false);
  const [pairFromClass, setPairFromClass] = useState('Cropland');
  const [pairToClass, setPairToClass] = useState('Built-up');
  const [pairNdvi1, setPairNdvi1] = useState(0.58);
  const [pairNdvi2, setPairNdvi2] = useState(0.12);
  const [pairNdbi1, setPairNdbi1] = useState(-0.18);
  const [pairNdbi2, setPairNdbi2] = useState(0.28);
  const [pairwiseResult, setPairwiseResult] = useState(null);
  const [evaluatingPair, setEvaluatingPair] = useState(false);

  const fetchEventsData = async () => {
    setEventsLoading(true);
    try {
      const [evList, evSum] = await Promise.all([
        eventsApi.getAll({
          change_type: eventChangeType !== 'ALL' ? eventChangeType : undefined,
          persistence_level: eventPersistence !== 'ALL' ? eventPersistence : undefined,
          min_severity: minSeverity > 0 ? minSeverity : undefined,
          search: eventSearch.trim() || undefined,
          limit: 100
        }),
        eventsApi.getSummary()
      ]);
      setEvents(evList);
      setEventSummary(evSum);
      if (evList.length > 0 && !selectedEvent) {
        setSelectedEvent(evList[0]);
      }
    } catch (err) {
      console.error('Failed to fetch events:', err);
    } finally {
      setEventsLoading(false);
    }
  };

  const fetchTrajectoriesData = async () => {
    setTrajLoading(true);
    try {
      const [trajsData, sumData] = await Promise.all([
        changeApi.getTrajectories(),
        changeApi.getSummary()
      ]);
      setTrajectories(trajsData);
      setChangeSummary(sumData);
      if (trajsData.length > 0 && !selectedUnit) {
        setSelectedUnit(trajsData[1]);
      }
    } catch (err) {
      console.error('Failed to fetch trajectories:', err);
    } finally {
      setTrajLoading(false);
    }
  };

  useEffect(() => {
    fetchEventsData();
  }, [eventChangeType, eventPersistence, minSeverity]);

  useEffect(() => {
    fetchTrajectoriesData();
  }, []);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchEventsData();
  };

  const handleGenerateEvents = async () => {
    setGeneratingEvents(true);
    setGenMessage(null);
    try {
      const res = await eventsApi.generateFromVerification();
      setGenMessage(res.message);
      await fetchEventsData();
    } catch (err) {
      setGenMessage('Error auto-generating events: ' + (err.message || 'Server error'));
    } finally {
      setGeneratingEvents(false);
    }
  };

  const handleCreateEvent = async (e) => {
    e.preventDefault();
    try {
      const payload = {
        location_id: newLocId,
        location_name: newLocName,
        coordinates: [parseFloat(newLon), parseFloat(newLat)],
        previous_class: newPrevClass,
        current_class: newCurrClass,
        change_type: 'persistent',
        persistence_level: 'persistent',
        first_detected_date: '2024-04-15',
        confirmed_date: '2026-11-20',
        confidence: parseFloat(newConfidence),
        severity: parseFloat(newSeverity),
        area_affected_sqm: parseFloat(newAreaHa) * 10000.0,
        trajectory: [newPrevClass, 'Bare/Sparse land', newCurrClass]
      };
      await eventsApi.create(payload);
      setShowCreateModal(false);
      await fetchEventsData();
    } catch (err) {
      alert('Failed to register event: ' + err.message);
    }
  };

  const handleDownloadGeoJson = async () => {
    try {
      const geojson = await eventsApi.exportGeoJson({
        change_type: eventChangeType !== 'ALL' ? eventChangeType : undefined,
        persistence_level: eventPersistence !== 'ALL' ? eventPersistence : undefined,
        min_severity: minSeverity > 0 ? minSeverity : undefined
      });
      const blob = new Blob([JSON.stringify(geojson, null, 2)], { type: 'application/geo+json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'landxai_events.geojson';
      a.click();
      URL.revokeObjectURL(url);
    } catch (err) {
      alert('GeoJSON export error: ' + err.message);
    }
  };

  const handleRunPairwise = async () => {
    setEvaluatingPair(true);
    try {
      const payload = {
        obs1: { date: '2022-04-15', lulc: pairFromClass, ndvi: pairNdvi1, ndbi: pairNdbi1, ndwi: -0.15 },
        obs2: { date: '2026-11-20', lulc: pairToClass, ndvi: pairNdvi2, ndbi: pairNdbi2, ndwi: -0.35 }
      };
      const res = await changeApi.detectPairwise(payload);
      setPairwiseResult(res);
    } catch (err) {
      console.error('Pairwise change detection error:', err);
    } finally {
      setEvaluatingPair(false);
    }
  };

  const spectralChartData = selectedUnit?.steps?.map(s => ({
    date: s.date,
    season: s.season,
    ndvi: s.ndvi,
    ndbi: s.ndbi,
    ndwi: s.ndwi,
    class: s.lulc_class
  })) || [];

  return (
    <div style={{ padding: '1.5rem', maxWidth: '1440px', margin: '0 auto' }}>
      {/* Top Banner & Tab Navigation */}
      <div style={{ 
        display: 'flex', justifyContent: 'space-between', alignItems: 'center', 
        marginBottom: '1.25rem', background: '#ffffff', padding: '1.25rem 1.5rem',
        borderRadius: '8px', border: '1px solid #e0e0e0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
      }}>
        <div>
          <h1 style={{ margin: '0 0 0.25rem 0', fontSize: '1.6rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <MdTimeline style={{ color: '#1a73e8' }} /> Land Transformation Events & Trajectories
          </h1>
          <p style={{ margin: 0, color: '#666', fontSize: '0.9rem' }}>
            Multi-temporal discrete event coding (KRL-NNNNNN), trajectory verification, and historical land conversion logs.
          </p>
        </div>

        {/* Tab Buttons */}
        <div style={{ display: 'flex', gap: '0.5rem', background: '#f1f3f4', padding: '0.3rem', borderRadius: '6px' }}>
          <button
            onClick={() => setActiveTab('events')}
            style={{
              padding: '0.5rem 1.1rem', borderRadius: '5px', border: 'none', cursor: 'pointer',
              fontWeight: 600, fontSize: '0.85rem',
              background: activeTab === 'events' ? '#1a73e8' : 'transparent',
              color: activeTab === 'events' ? '#fff' : '#555',
              transition: 'all 0.15s ease'
            }}
          >
            Phase 7: Event Engine (KRL)
          </button>
          <button
            onClick={() => setActiveTab('trajectories')}
            style={{
              padding: '0.5rem 1.1rem', borderRadius: '5px', border: 'none', cursor: 'pointer',
              fontWeight: 600, fontSize: '0.85rem',
              background: activeTab === 'trajectories' ? '#1a73e8' : 'transparent',
              color: activeTab === 'trajectories' ? '#fff' : '#555',
              transition: 'all 0.15s ease'
            }}
          >
            Phase 5: Trajectories & Indices
          </button>
        </div>
      </div>

      {/* ===================== TAB 1: EVENT ENGINE ===================== */}
      {activeTab === 'events' && (
        <div>
          {/* KPI Summary Cards */}
          {eventSummary && (
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', gap: '1rem', marginBottom: '1.25rem' }}>
              <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>Registered Events</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#1a73e8', margin: '0.25rem 0' }}>
                  {eventSummary.total_events}
                </div>
                <div style={{ fontSize: '0.8rem', color: '#888' }}>Standard KRL-NNNNNN Codes</div>
              </div>

              <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>High Severity Events</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#e53935', margin: '0.25rem 0' }}>
                  {eventSummary.high_severity_count}
                </div>
                <div style={{ fontSize: '0.8rem', color: '#888' }}>Severity threshold ≥ 0.70</div>
              </div>

              <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>Cumulative Impact Area</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#2e7d32', margin: '0.25rem 0' }}>
                  {eventSummary.total_area_affected_hectares} ha
                </div>
                <div style={{ fontSize: '0.8rem', color: '#888' }}>{(eventSummary.total_area_affected_sqm / 1e6).toFixed(2)} km² verified conversion</div>
              </div>

              <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>Dominant Mode</div>
                <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: '#7B1FA2', margin: '0.4rem 0' }}>
                  Persistent Transitions
                </div>
                <div style={{ fontSize: '0.8rem', color: '#666' }}>
                  {eventSummary.by_change_type?.persistent || 0} irreversible urbanizing parcels
                </div>
              </div>
            </div>
          )}

          {/* Action & Filter Toolbar */}
          <div style={{ 
            background: '#fff', padding: '1rem 1.25rem', borderRadius: '8px', 
            border: '1px solid #e0e0e0', marginBottom: '1.25rem',
            display: 'flex', flexWrap: 'wrap', gap: '0.75rem', alignItems: 'center', justifyContent: 'space-between'
          }}>
            {/* Filter controls */}
            <form onSubmit={handleSearchSubmit} style={{ display: 'flex', gap: '0.5rem', flex: '1 1 320px' }}>
              <div style={{ position: 'relative', width: '100%' }}>
                <MdSearch style={{ position: 'absolute', left: '10px', top: '10px', color: '#888', fontSize: '1.1rem' }} />
                <input
                  type="text"
                  placeholder="Search KRL code, station name, or LULC class..."
                  value={eventSearch}
                  onChange={(e) => setEventSearch(e.target.value)}
                  style={{ width: '100%', padding: '0.5rem 0.5rem 0.5rem 2rem', borderRadius: '6px', border: '1px solid #ccc', fontSize: '0.85rem', boxSizing: 'border-box' }}
                />
              </div>
              <button type="submit" style={{ padding: '0.5rem 1rem', background: '#f1f3f4', border: '1px solid #ccc', borderRadius: '6px', cursor: 'pointer', fontSize: '0.85rem' }}>
                Filter
              </button>
            </form>

            <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
              <select
                value={eventChangeType}
                onChange={(e) => setEventChangeType(e.target.value)}
                style={{ padding: '0.5rem', borderRadius: '6px', border: '1px solid #ccc', fontSize: '0.85rem' }}
              >
                <option value="ALL">All Change Types</option>
                <option value="persistent">Persistent</option>
                <option value="gradual">Gradual</option>
                <option value="sudden">Sudden</option>
                <option value="seasonal">Seasonal</option>
                <option value="anomalous">Anomalous</option>
              </select>

              <select
                value={minSeverity}
                onChange={(e) => setMinSeverity(parseFloat(e.target.value))}
                style={{ padding: '0.5rem', borderRadius: '6px', border: '1px solid #ccc', fontSize: '0.85rem' }}
              >
                <option value="0.0">All Severities</option>
                <option value="0.50">Severity ≥ 50%</option>
                <option value="0.70">High (≥ 70%)</option>
                <option value="0.80">Critical (≥ 80%)</option>
              </select>

              <button
                onClick={fetchEventsData}
                disabled={eventsLoading}
                style={{ padding: '0.5rem 0.75rem', background: '#fff', border: '1px solid #ccc', borderRadius: '6px', cursor: 'pointer' }}
                title="Refresh"
              >
                <MdRefresh />
              </button>
            </div>

            {/* Action buttons: Export CSV, GeoJSON, Generate, Register */}
            <div style={{ display: 'flex', gap: '0.5rem' }}>
              <a
                href={eventsApi.exportCsvUrl({ change_type: eventChangeType, persistence_level: eventPersistence, min_severity: minSeverity })}
                download="landxai_events.csv"
                style={{
                  display: 'flex', alignItems: 'center', gap: '0.3rem', padding: '0.5rem 0.85rem',
                  borderRadius: '6px', border: '1px solid #2e7d32', background: '#e8f5e9', color: '#2e7d32',
                  fontSize: '0.85rem', fontWeight: 600, textDecoration: 'none'
                }}
              >
                <MdFileDownload /> CSV
              </a>

              <button
                onClick={handleDownloadGeoJson}
                style={{
                  display: 'flex', alignItems: 'center', gap: '0.3rem', padding: '0.5rem 0.85rem',
                  borderRadius: '6px', border: '1px solid #1a73e8', background: '#e8f0fe', color: '#1a73e8',
                  fontSize: '0.85rem', fontWeight: 600, cursor: 'pointer'
                }}
              >
                <MdFileDownload /> GeoJSON
              </button>

              <button
                onClick={handleGenerateEvents}
                disabled={generatingEvents}
                style={{
                  display: 'flex', alignItems: 'center', gap: '0.3rem', padding: '0.5rem 0.85rem',
                  borderRadius: '6px', border: '1px solid #7b1fa2', background: '#f3e5f5', color: '#7b1fa2',
                  fontSize: '0.85rem', fontWeight: 600, cursor: 'pointer'
                }}
              >
                <MdAutoMode /> {generatingEvents ? 'Generating...' : 'Auto-Generate'}
              </button>

              <button
                onClick={() => setShowCreateModal(true)}
                style={{
                  display: 'flex', alignItems: 'center', gap: '0.3rem', padding: '0.5rem 0.85rem',
                  borderRadius: '6px', border: 'none', background: '#1a73e8', color: '#fff',
                  fontSize: '0.85rem', fontWeight: 600, cursor: 'pointer'
                }}
              >
                <MdAddCircleOutline /> Register
              </button>
            </div>
          </div>

          {genMessage && (
            <div style={{ padding: '0.75rem 1rem', background: '#e8f0fe', border: '1px solid #b3d1ff', borderRadius: '6px', color: '#1a73e8', fontSize: '0.85rem', marginBottom: '1rem' }}>
              ℹ️ {genMessage}
            </div>
          )}

          {/* Master-Detail Layout: Table of Events (60%) vs Event Inspector (40%) */}
          <div style={{ display: 'grid', gridTemplateColumns: '1.6fr 1fr', gap: '1.25rem' }}>
            {/* Events List Table */}
            <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', overflow: 'hidden' }}>
              <div style={{ padding: '0.75rem 1rem', background: '#f8f9fa', borderBottom: '1px solid #e0e0e0', fontWeight: 600, fontSize: '0.9rem', color: '#444' }}>
                Land Transformation Event Registry ({events.length} records)
              </div>
              <div style={{ maxHeight: '640px', overflowY: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem', textAlign: 'left' }}>
                  <thead style={{ background: '#fcfcfc', borderBottom: '1px solid #eee' }}>
                    <tr>
                      <th style={{ padding: '0.6rem 0.75rem' }}>Event Code</th>
                      <th style={{ padding: '0.6rem 0.75rem' }}>Location</th>
                      <th style={{ padding: '0.6rem 0.75rem' }}>Transition</th>
                      <th style={{ padding: '0.6rem 0.75rem' }}>Type</th>
                      <th style={{ padding: '0.6rem 0.75rem' }}>Severity</th>
                      <th style={{ padding: '0.6rem 0.75rem' }}>Area</th>
                    </tr>
                  </thead>
                  <tbody>
                    {events.map((ev) => {
                      const isSelected = selectedEvent?.event_code === ev.event_code;
                      const typeColor = TYPE_COLORS[ev.change_type] || '#777';
                      return (
                        <tr
                          key={ev.event_code}
                          onClick={() => setSelectedEvent(ev)}
                          style={{
                            cursor: 'pointer',
                            borderBottom: '1px solid #f0f0f0',
                            background: isSelected ? '#f0f7ff' : '#fff'
                          }}
                        >
                          <td style={{ padding: '0.65rem 0.75rem', fontWeight: 'bold', color: '#1a73e8', fontFamily: 'monospace' }}>
                            {ev.event_code}
                          </td>
                          <td style={{ padding: '0.65rem 0.75rem' }}>
                            <div style={{ fontWeight: 600, color: '#333' }}>{ev.location_name || ev.location_id}</div>
                            <div style={{ fontSize: '0.75rem', color: '#888' }}>{ev.study_area_name}</div>
                          </td>
                          <td style={{ padding: '0.65rem 0.75rem' }}>
                            <div style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                              <span style={{ fontSize: '0.75rem', padding: '0.1rem 0.4rem', borderRadius: '3px', background: CLASS_COLORS[ev.previous_class] || '#ccc', color: '#fff' }}>
                                {ev.previous_class}
                              </span>
                              <span>→</span>
                              <span style={{ fontSize: '0.75rem', padding: '0.1rem 0.4rem', borderRadius: '3px', background: CLASS_COLORS[ev.current_class] || '#ccc', color: '#fff' }}>
                                {ev.current_class}
                              </span>
                            </div>
                          </td>
                          <td style={{ padding: '0.65rem 0.75rem' }}>
                            <span style={{ fontSize: '0.75rem', padding: '0.15rem 0.4rem', borderRadius: '4px', background: `${typeColor}20`, color: typeColor, fontWeight: 600, textTransform: 'capitalize' }}>
                              {ev.change_type}
                            </span>
                          </td>
                          <td style={{ padding: '0.65rem 0.75rem' }}>
                            <span style={{ fontWeight: 600, color: ev.severity >= 0.7 ? '#d32f2f' : '#f57c00' }}>
                              {(ev.severity * 100).toFixed(0)}%
                            </span>
                          </td>
                          <td style={{ padding: '0.65rem 0.75rem', color: '#555' }}>
                            {ev.area_affected_hectares ? `${ev.area_affected_hectares} ha` : `${(ev.area_affected_sqm / 10000).toFixed(1)} ha`}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Event Detail Inspector Card */}
            {selectedEvent ? (
              <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', padding: '1.25rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #eee', paddingBottom: '0.75rem', marginBottom: '1rem' }}>
                  <div>
                    <span style={{ fontSize: '0.8rem', color: '#888' }}>OFFICIAL EVENT RECORD</span>
                    <h3 style={{ margin: '0.2rem 0 0 0', color: '#1a1a2e', fontSize: '1.3rem', fontFamily: 'monospace' }}>
                      {selectedEvent.event_code}
                    </h3>
                  </div>
                  <span style={{
                    fontSize: '0.75rem', fontWeight: 600, textTransform: 'uppercase',
                    padding: '0.25rem 0.6rem', borderRadius: '12px',
                    background: `${TYPE_COLORS[selectedEvent.change_type] || '#777'}20`,
                    color: TYPE_COLORS[selectedEvent.change_type] || '#333'
                  }}>
                    {selectedEvent.change_type}
                  </span>
                </div>

                <div style={{ marginBottom: '1rem' }}>
                  <div style={{ fontSize: '1rem', fontWeight: 600, color: '#1a1a2e' }}>
                    {selectedEvent.location_name || selectedEvent.location_id}
                  </div>
                  <div style={{ fontSize: '0.8rem', color: '#666', display: 'flex', alignItems: 'center', gap: '0.3rem', marginTop: '0.2rem' }}>
                    <MdLocationOn style={{ color: '#1a73e8' }} />
                    {selectedEvent.coordinates ? `[${selectedEvent.coordinates[0].toFixed(4)}, ${selectedEvent.coordinates[1].toFixed(4)}]` : 'Coordinates registered'}
                    {' '}• {selectedEvent.study_area_name}
                  </div>
                </div>

                {/* Transition Flow */}
                <div style={{ background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px', marginBottom: '1rem' }}>
                  <div style={{ fontSize: '0.75rem', color: '#666', marginBottom: '0.4rem', textTransform: 'uppercase' }}>Observed Class Transition</div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                    <span style={{ padding: '0.3rem 0.6rem', borderRadius: '4px', background: CLASS_COLORS[selectedEvent.previous_class] || '#999', color: '#fff', fontWeight: 'bold', fontSize: '0.85rem' }}>
                      {selectedEvent.previous_class}
                    </span>
                    <span style={{ fontSize: '1.2rem', color: '#999' }}>→</span>
                    <span style={{ padding: '0.3rem 0.6rem', borderRadius: '4px', background: CLASS_COLORS[selectedEvent.current_class] || '#999', color: '#fff', fontWeight: 'bold', fontSize: '0.85rem' }}>
                      {selectedEvent.current_class}
                    </span>
                  </div>
                </div>

                {/* Metrics Grid */}
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.75rem', marginBottom: '1rem' }}>
                  <div style={{ border: '1px solid #eee', padding: '0.5rem', borderRadius: '5px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>COMPOSITE CONFIDENCE</div>
                    <div style={{ fontSize: '1.1rem', fontWeight: 'bold', color: '#1a73e8' }}>
                      {selectedEvent.confidence ? `${(selectedEvent.confidence * 100).toFixed(1)}%` : 'N/A'}
                    </div>
                  </div>
                  <div style={{ border: '1px solid #eee', padding: '0.5rem', borderRadius: '5px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>ECOLOGICAL SEVERITY</div>
                    <div style={{ fontSize: '1.1rem', fontWeight: 'bold', color: selectedEvent.severity >= 0.7 ? '#d32f2f' : '#f57c00' }}>
                      {selectedEvent.severity ? `${(selectedEvent.severity * 100).toFixed(0)}%` : 'N/A'}
                    </div>
                  </div>
                  <div style={{ border: '1px solid #eee', padding: '0.5rem', borderRadius: '5px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>FIRST DETECTED</div>
                    <div style={{ fontSize: '0.85rem', fontWeight: 600, color: '#333' }}>
                      {selectedEvent.first_detected_date || '2023-04-15'}
                    </div>
                  </div>
                  <div style={{ border: '1px solid #eee', padding: '0.5rem', borderRadius: '5px' }}>
                    <div style={{ fontSize: '0.7rem', color: '#888' }}>CONFIRMED STABLE</div>
                    <div style={{ fontSize: '0.85rem', fontWeight: 600, color: '#333' }}>
                      {selectedEvent.confirmed_date || '2026-11-20'}
                    </div>
                  </div>
                </div>

                {/* Evidence & Trajectory details */}
                {selectedEvent.trajectory && (
                  <div style={{ marginBottom: '1rem' }}>
                    <div style={{ fontSize: '0.75rem', color: '#666', marginBottom: '0.3rem' }}>Multi-Year Trajectory Step Sequence:</div>
                    <div style={{ display: 'flex', gap: '0.3rem', flexWrap: 'wrap' }}>
                      {selectedEvent.trajectory.map((step, idx) => (
                        <span key={idx} style={{ fontSize: '0.75rem', padding: '0.2rem 0.5rem', background: '#f1f3f4', borderRadius: '4px', border: '1px solid #ddd' }}>
                          {idx + 1}. {step}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {selectedEvent.metadata?.evidence_summary && (
                  <div style={{ background: '#fff9e6', border: '1px solid #ffeaa7', padding: '0.75rem', borderRadius: '6px', fontSize: '0.8rem', color: '#7a5a00' }}>
                    <strong>Scientific Grounding:</strong> {selectedEvent.metadata.evidence_summary}
                  </div>
                )}
              </div>
            ) : (
              <div style={{ background: '#fff', borderRadius: '8px', border: '1px solid #e0e0e0', padding: '3rem', textAlign: 'center', color: '#888' }}>
                <MdTimeline size={40} style={{ color: '#ccc', marginBottom: '0.5rem' }} />
                <div>Select an event from the registry to inspect verification telemetry.</div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ===================== TAB 2: TEMPORAL CHANGE TRAJECTORIES ===================== */}
      {activeTab === 'trajectories' && (
        <div>
          {/* Summary KPI Cards */}
          {changeSummary && (
            <div style={{ 
              display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))', 
              gap: '1rem', marginBottom: '1.5rem' 
            }}>
              <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>Monitored Spatial Units</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#1a73e8', margin: '0.25rem 0' }}>
                  {changeSummary.total_units_analyzed}
                </div>
                <div style={{ fontSize: '0.8rem', color: '#888' }}>Bengaluru Urban Pilot Stations</div>
              </div>

              <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>Structural Transformations</div>
                <div style={{ fontSize: '1.8rem', fontWeight: 'bold', color: '#e53935', margin: '0.25rem 0' }}>
                  {changeSummary.total_transformed_units} <span style={{ fontSize: '1rem', color: '#666' }}>({changeSummary.transformation_rate_pct}%)</span>
                </div>
                <div style={{ fontSize: '0.8rem', color: '#888' }}>Net categorical land change</div>
              </div>

              <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>Change Modes Breakdown</div>
                <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.5rem', flexWrap: 'wrap' }}>
                  {Object.entries(changeSummary.change_type_breakdown).map(([tName, cnt]) => (
                    <span key={tName} style={{ 
                      fontSize: '0.75rem', padding: '0.2rem 0.5rem', borderRadius: '4px',
                      background: `${TYPE_COLORS[tName] || '#777'}20`, color: TYPE_COLORS[tName] || '#333',
                      fontWeight: 600
                    }}>
                      {tName}: {cnt}
                    </span>
                  ))}
                </div>
              </div>

              <div style={{ background: '#fff', padding: '1.25rem', borderRadius: '8px', border: '1px solid #e0e0e0' }}>
                <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>Top Transition Trajectory</div>
                <div style={{ fontSize: '1.1rem', fontWeight: 'bold', color: '#333', margin: '0.4rem 0' }}>
                  {changeSummary.dominant_transitions[0]?.transition || 'None detected'}
                </div>
                <div style={{ fontSize: '0.8rem', color: '#666' }}>
                  {changeSummary.dominant_transitions[0]?.count || 0} spatial parcels observed
                </div>
              </div>
            </div>
          )}

          {/* Trajectories Inspector Layout */}
          <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1.8fr', gap: '1.5rem' }}>
            {/* List */}
            <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.25rem' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                <input 
                  type="text"
                  placeholder="Filter stations..."
                  value={trajSearch}
                  onChange={(e) => setTrajSearch(e.target.value)}
                  style={{ width: '60%', padding: '0.4rem 0.6rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.85rem' }}
                />
                <button 
                  onClick={() => setShowPairwiseModal(true)}
                  style={{ 
                    display: 'flex', alignItems: 'center', gap: '0.3rem', padding: '0.4rem 0.75rem', 
                    borderRadius: '4px', border: '1px solid #1a73e8', background: '#e8f0fe', color: '#1a73e8',
                    cursor: 'pointer', fontSize: '0.8rem', fontWeight: 600
                  }}
                >
                  <MdCompareArrows /> Bi-Temporal
                </button>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem', maxHeight: '640px', overflowY: 'auto' }}>
                {trajectories
                  .filter(t => t.location_name.toLowerCase().includes(trajSearch.toLowerCase()) || t.location_id.toLowerCase().includes(trajSearch.toLowerCase()))
                  .map(t => {
                    const isSelected = selectedUnit?.location_id === t.location_id;
                    const typeColor = TYPE_COLORS[t.change_type] || '#777';
                    return (
                      <div 
                        key={t.location_id}
                        onClick={() => setSelectedUnit(t)}
                        style={{
                          padding: '1rem', borderRadius: '6px', cursor: 'pointer',
                          border: isSelected ? '2px solid #1a73e8' : '1px solid #e0e0e0',
                          background: isSelected ? '#f0f7ff' : '#fff'
                        }}
                      >
                        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.3rem' }}>
                          <div style={{ fontWeight: 600, fontSize: '0.9rem' }}>{t.location_name}</div>
                          <span style={{ fontSize: '0.7rem', padding: '0.15rem 0.4rem', borderRadius: '4px', background: `${typeColor}20`, color: typeColor, fontWeight: 600 }}>
                            {t.change_type}
                          </span>
                        </div>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.3rem', margin: '0.4rem 0' }}>
                          <span style={{ fontSize: '0.75rem', padding: '0.1rem 0.35rem', borderRadius: '3px', background: CLASS_COLORS[t.initial_class] || '#ccc', color: '#fff' }}>
                            {t.initial_class}
                          </span>
                          <span>→</span>
                          <span style={{ fontSize: '0.75rem', padding: '0.1rem 0.35rem', borderRadius: '3px', background: CLASS_COLORS[t.latest_class] || '#ccc', color: '#fff' }}>
                            {t.latest_class}
                          </span>
                          <span style={{ fontSize: '0.75rem', color: '#777', marginLeft: 'auto' }}>
                            Severity: {(t.ecological_severity * 100).toFixed(0)}%
                          </span>
                        </div>
                      </div>
                    );
                })}
              </div>
            </div>

            {/* Right: Charts & Transitions */}
            {selectedUnit ? (
              <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.5rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid #eee', paddingBottom: '0.75rem', marginBottom: '1rem' }}>
                  <div>
                    <h3 style={{ margin: 0, color: '#1a1a2e' }}>{selectedUnit.location_name}</h3>
                    <div style={{ fontSize: '0.8rem', color: '#666' }}>{selectedUnit.location_id} • {selectedUnit.zone}</div>
                  </div>
                  <span style={{ padding: '0.2rem 0.6rem', borderRadius: '4px', background: `${TYPE_COLORS[selectedUnit.change_type]}20`, color: TYPE_COLORS[selectedUnit.change_type], fontWeight: 600, fontSize: '0.8rem' }}>
                    {selectedUnit.change_type}
                  </span>
                </div>

                <div style={{ height: '220px', width: '100%', marginBottom: '1.5rem' }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={spectralChartData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#eee" />
                      <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                      <YAxis domain={[-0.6, 1.0]} tick={{ fontSize: 11 }} />
                      <Tooltip />
                      <Legend />
                      <Line type="monotone" dataKey="ndvi" name="NDVI" stroke="#4DAF4A" strokeWidth={2} dot={{ r: 3 }} />
                      <Line type="monotone" dataKey="ndbi" name="NDBI" stroke="#E41A1C" strokeWidth={2} dot={{ r: 3 }} />
                      <Line type="monotone" dataKey="ndwi" name="NDWI" stroke="#377EB8" strokeWidth={2} dot={{ r: 3 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>

                <h4 style={{ margin: '0 0 0.5rem 0', fontSize: '0.9rem', color: '#555' }}>Transitions Observed</h4>
                {selectedUnit.transitions.map((trans, idx) => (
                  <div key={idx} style={{ padding: '0.6rem', background: '#fff9f0', border: '1px solid #ffe8cc', borderRadius: '6px', fontSize: '0.85rem', marginBottom: '0.5rem' }}>
                    <strong>{trans.from_date} → {trans.to_date}:</strong>{' '}
                    <span style={{ color: CLASS_COLORS[trans.from_class], fontWeight: 'bold' }}>{trans.from_class}</span> converted to{' '}
                    <span style={{ color: CLASS_COLORS[trans.to_class], fontWeight: 'bold' }}>{trans.to_class}</span>
                  </div>
                ))}
              </div>
            ) : null}
          </div>
        </div>
      )}

      {/* MODAL: MANUAL EVENT REGISTRATION */}
      {showCreateModal && (
        <div style={{ position: 'fixed', top: 0, left: 0, right: 0, bottom: 0, background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1000 }}>
          <div style={{ background: '#fff', width: '520px', borderRadius: '8px', padding: '1.5rem', boxShadow: '0 4px 20px rgba(0,0,0,0.2)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', borderBottom: '1px solid #eee', paddingBottom: '0.5rem' }}>
              <h3 style={{ margin: 0, fontSize: '1.2rem', color: '#1a1a2e' }}>Register Land Transformation Event</h3>
              <button onClick={() => setShowCreateModal(false)} style={{ background: 'none', border: 'none', cursor: 'pointer', fontSize: '1.2rem' }}><MdClose /></button>
            </div>
            <form onSubmit={handleCreateEvent} style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
              <div>
                <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Station / Location Name:</label>
                <input type="text" value={newLocName} onChange={(e) => setNewLocName(e.target.value)} required style={{ width: '100%', padding: '0.4rem', borderRadius: '4px', border: '1px solid #ccc' }} />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                <div>
                  <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Location Identifier:</label>
                  <input type="text" value={newLocId} onChange={(e) => setNewLocId(e.target.value)} required style={{ width: '100%', padding: '0.4rem', borderRadius: '4px', border: '1px solid #ccc' }} />
                </div>
                <div>
                  <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Area (Hectares):</label>
                  <input type="number" step="1.0" value={newAreaHa} onChange={(e) => setNewAreaHa(e.target.value)} required style={{ width: '100%', padding: '0.4rem', borderRadius: '4px', border: '1px solid #ccc' }} />
                </div>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                <div>
                  <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Initial Class:</label>
                  <select value={newPrevClass} onChange={(e) => setNewPrevClass(e.target.value)} style={{ width: '100%', padding: '0.4rem' }}>
                    {Object.keys(CLASS_COLORS).map(c => <option key={c} value={c}>{c}</option>)}
                  </select>
                </div>
                <div>
                  <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Current Class:</label>
                  <select value={newCurrClass} onChange={(e) => setNewCurrClass(e.target.value)} style={{ width: '100%', padding: '0.4rem' }}>
                    {Object.keys(CLASS_COLORS).map(c => <option key={c} value={c}>{c}</option>)}
                  </select>
                </div>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                <div>
                  <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Longitude:</label>
                  <input type="number" step="0.001" value={newLon} onChange={(e) => setNewLon(e.target.value)} style={{ width: '100%', padding: '0.4rem' }} />
                </div>
                <div>
                  <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Latitude:</label>
                  <input type="number" step="0.001" value={newLat} onChange={(e) => setNewLat(e.target.value)} style={{ width: '100%', padding: '0.4rem' }} />
                </div>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                <div>
                  <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Confidence (0-1):</label>
                  <input type="number" step="0.01" min="0" max="1" value={newConfidence} onChange={(e) => setNewConfidence(e.target.value)} style={{ width: '100%', padding: '0.4rem' }} />
                </div>
                <div>
                  <label style={{ fontSize: '0.75rem', display: 'block', marginBottom: '0.2rem' }}>Severity (0-1):</label>
                  <input type="number" step="0.01" min="0" max="1" value={newSeverity} onChange={(e) => setNewSeverity(e.target.value)} style={{ width: '100%', padding: '0.4rem' }} />
                </div>
              </div>
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.5rem', marginTop: '1rem' }}>
                <button type="button" onClick={() => setShowCreateModal(false)} style={{ padding: '0.5rem 1rem', background: '#eee', border: 'none', borderRadius: '4px', cursor: 'pointer' }}>Cancel</button>
                <button type="submit" style={{ padding: '0.5rem 1.25rem', background: '#1a73e8', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 600 }}>Save Event</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* BI-TEMPORAL COMPARATOR MODAL */}
      {showPairwiseModal && (
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
          background: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{ background: '#fff', width: '600px', borderRadius: '8px', padding: '1.5rem', boxShadow: '0 4px 16px rgba(0,0,0,0.2)' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', borderBottom: '1px solid #eee', paddingBottom: '0.5rem' }}>
              <h3 style={{ margin: 0, fontSize: '1.2rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <MdCompareArrows style={{ color: '#1a73e8' }} /> Bi-Temporal Pairwise Change Simulator
              </h3>
              <button onClick={() => setShowPairwiseModal(false)} style={{ background: 'none', border: 'none', cursor: 'pointer', fontSize: '1.2rem' }}>
                <MdClose />
              </button>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
              <div style={{ background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px' }}>
                <h4 style={{ margin: '0 0 0.5rem 0', fontSize: '0.85rem' }}>Epoch 1 (Pre-Conversion)</h4>
                <div style={{ marginBottom: '0.5rem' }}>
                  <label style={{ fontSize: '0.75rem', display: 'block' }}>Class:</label>
                  <select value={pairFromClass} onChange={(e) => setPairFromClass(e.target.value)} style={{ width: '100%', padding: '0.3rem' }}>
                    {Object.keys(CLASS_COLORS).map(c => <option key={c} value={c}>{c}</option>)}
                  </select>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                  <div>
                    <label style={{ fontSize: '0.75rem', display: 'block' }}>NDVI:</label>
                    <input type="number" step="0.05" value={pairNdvi1} onChange={(e) => setPairNdvi1(parseFloat(e.target.value))} style={{ width: '100%', padding: '0.2rem' }} />
                  </div>
                  <div>
                    <label style={{ fontSize: '0.75rem', display: 'block' }}>NDBI:</label>
                    <input type="number" step="0.05" value={pairNdbi1} onChange={(e) => setPairNdbi1(parseFloat(e.target.value))} style={{ width: '100%', padding: '0.2rem' }} />
                  </div>
                </div>
              </div>

              <div style={{ background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px' }}>
                <h4 style={{ margin: '0 0 0.5rem 0', fontSize: '0.85rem' }}>Epoch 2 (Post-Conversion)</h4>
                <div style={{ marginBottom: '0.5rem' }}>
                  <label style={{ fontSize: '0.75rem', display: 'block' }}>Class:</label>
                  <select value={pairToClass} onChange={(e) => setPairToClass(e.target.value)} style={{ width: '100%', padding: '0.3rem' }}>
                    {Object.keys(CLASS_COLORS).map(c => <option key={c} value={c}>{c}</option>)}
                  </select>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem' }}>
                  <div>
                    <label style={{ fontSize: '0.75rem', display: 'block' }}>NDVI:</label>
                    <input type="number" step="0.05" value={pairNdvi2} onChange={(e) => setPairNdvi2(parseFloat(e.target.value))} style={{ width: '100%', padding: '0.2rem' }} />
                  </div>
                  <div>
                    <label style={{ fontSize: '0.75rem', display: 'block' }}>NDBI:</label>
                    <input type="number" step="0.05" value={pairNdbi2} onChange={(e) => setPairNdbi2(parseFloat(e.target.value))} style={{ width: '100%', padding: '0.2rem' }} />
                  </div>
                </div>
              </div>
            </div>

            <button 
              onClick={handleRunPairwise} 
              disabled={evaluatingPair}
              style={{
                width: '100%', background: '#1a73e8', color: '#fff', padding: '0.6rem',
                border: 'none', borderRadius: '6px', cursor: 'pointer', fontWeight: 600, marginBottom: '1rem'
              }}
            >
              {evaluatingPair ? 'Calculating...' : 'Run Pairwise Difference'}
            </button>

            {pairwiseResult && (
              <div style={{ background: '#f0f7ff', border: '1px solid #c2e0ff', padding: '1rem', borderRadius: '6px', fontSize: '0.85rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                  <span>Transition: <strong>{pairwiseResult.from_class} → {pairwiseResult.to_class}</strong></span>
                  <span style={{ 
                    padding: '0.15rem 0.5rem', borderRadius: '4px', fontWeight: 600,
                    background: `${TYPE_COLORS[pairwiseResult.change_type]}20`, color: TYPE_COLORS[pairwiseResult.change_type]
                  }}>
                    {pairwiseResult.change_type}
                  </span>
                </div>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem', color: '#555' }}>
                  <div>ΔNDVI: <strong>{pairwiseResult.spectral_diff.delta_ndvi}</strong></div>
                  <div>ΔNDBI: <strong>{pairwiseResult.spectral_diff.delta_ndbi}</strong></div>
                  <div>Distance: <strong>{pairwiseResult.spectral_diff.spectral_euclidean_distance}</strong></div>
                  <div>Ecological Severity: <strong>{(pairwiseResult.ecological_severity * 100).toFixed(0)}%</strong></div>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default Events;
