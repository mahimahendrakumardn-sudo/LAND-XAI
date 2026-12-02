import React, { useState, useEffect, useCallback } from 'react';
import {
  MdStorage,
  MdRefresh,
  MdCheckCircle,
  MdTableChart,
  MdHistory,
  MdFlashOn,
  MdPlayArrow,
  MdAutorenew,
  MdCode
} from 'react-icons/md';

const TABLES_LIST = [
  'alerts',
  'krl_events',
  'alert_recipients',
  'sms_notifications',
  'users',
  'auth_audit_logs',
  'database_transactions'
];

const PRESET_QUERIES = [
  { label: 'Active Alerts', sql: 'SELECT id, alert_code, severity, status, division, station_name, created_at FROM alerts ORDER BY id DESC LIMIT 15;' },
  { label: 'KRL Events', sql: 'SELECT id, event_code, previous_class, current_class, confidence, district, verified_at FROM krl_events ORDER BY id DESC LIMIT 15;' },
  { label: 'Recent SQL Writes', sql: 'SELECT id, operation, table_name, record_id, details, execution_time_ms, timestamp FROM database_transactions ORDER BY id DESC LIMIT 20;' },
  { label: 'Alert Recipients', sql: 'SELECT id, name, role, phone_number, area, is_active FROM alert_recipients ORDER BY id ASC;' },
  { label: 'SQLite WAL Check', sql: 'PRAGMA journal_mode;' }
];

const DatabaseAdmin = () => {
  const [stats, setStats] = useState(null);
  const [selectedTable, setSelectedTable] = useState('alerts');
  const [tableData, setTableData] = useState([]);
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(false);
  const [liveStream, setLiveStream] = useState(true);
  const [lastSyncedAt, setLastSyncedAt] = useState(null);
  const [benchmarkResult, setBenchmarkResult] = useState(null);

  const [sqlInput, setSqlInput] = useState(PRESET_QUERIES[0].sql);
  const [sqlResult, setSqlResult] = useState(null);
  const [sqlError, setSqlError] = useState(null);

  const loadDatabaseStats = useCallback(async () => {
    try {
      const res = await fetch('/api/database/stats');
      const data = await res.json();
      setStats(data);
      setLastSyncedAt(new Date().toLocaleTimeString());
    } catch (err) {
      console.error('Error fetching database stats:', err);
    }
  }, []);

  const loadTransactions = useCallback(async () => {
    try {
      const res = await fetch('/api/database/transactions?limit=25');
      const data = await res.json();
      setTransactions(data.transactions || []);
    } catch (err) {
      console.error('Error fetching transactions:', err);
    }
  }, []);

  const loadTableData = useCallback(async (tableName) => {
    try {
      const res = await fetch(`/api/database/tables/${tableName}?limit=25`);
      const data = await res.json();
      setTableData(data.records || []);
    } catch (err) {
      console.error(`Error loading table ${tableName}:`, err);
    }
  }, []);

  const refreshAll = useCallback(async () => {
    await Promise.all([
      loadDatabaseStats(),
      loadTransactions(),
      loadTableData(selectedTable)
    ]);
  }, [loadDatabaseStats, loadTransactions, loadTableData, selectedTable]);

  useEffect(() => {
    refreshAll();
  }, [refreshAll]);

  useEffect(() => {
    if (!liveStream) return;
    const interval = setInterval(() => {
      refreshAll();
    }, 3000);
    return () => clearInterval(interval);
  }, [liveStream, refreshAll]);

  const handleBenchmarkWrite = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/database/write-benchmark', { method: 'POST' });
      const data = await res.json();
      setBenchmarkResult(data);
      await refreshAll();
    } catch (err) {
      console.error('Benchmark write failed:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleRunLivePipelineScan = async () => {
    setLoading(true);
    try {
      const res = await fetch('/api/pipeline/auto-update-karnataka', { method: 'POST' });
      const data = await res.json();
      setBenchmarkResult({
        message: `Live Auto-Scan Persisted: ${data.evaluated_district} (+${data.new_events_count} KRL Event, +${data.new_alerts_count} Alert)`,
        transaction_id: data.generated_events?.[0]?.event_code || 'AUTO-SCAN',
        timestamp: data.timestamp
      });
      await refreshAll();
    } catch (err) {
      console.error('Live pipeline scan failed:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleExecuteSql = async (customSql) => {
    const queryToRun = customSql ?? sqlInput;
    setSqlError(null);
    try {
      const res = await fetch('/api/database/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sql: queryToRun })
      });
      const data = await res.json();
      if (!res.ok) {
        setSqlError(data.detail || 'SQL query rejected');
        setSqlResult(null);
      } else {
        setSqlResult(data);
      }
    } catch (err) {
      setSqlError(err.message || 'Network error');
    }
  };

  useEffect(() => {
    handleExecuteSql(PRESET_QUERIES[0].sql);
  }, []);

  return (
    <div style={{ padding: '1.5rem', background: '#0b1120', minHeight: '100%', color: '#f8fafc' }}>
      <div style={{ maxWidth: '1400px', margin: '0 auto' }}>
        {/* Page Title & Action Bar */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '1rem', marginBottom: '1.5rem' }}>
          <div>
            <h1 style={{ fontSize: '1.5rem', fontWeight: '800', margin: 0, display: 'flex', alignItems: 'center', gap: '8px', color: '#ffffff' }}>
              <MdStorage size={26} color="#3b82f6" />
              Live Runtime Relational Database & SQL Telemetry
              <span style={{
                fontSize: '0.7rem',
                padding: '3px 10px',
                borderRadius: '9999px',
                background: liveStream ? 'rgba(16, 185, 129, 0.2)' : 'rgba(100, 116, 139, 0.2)',
                color: liveStream ? '#34d399' : '#94a3b8',
                border: `1px solid ${liveStream ? 'rgba(16, 185, 129, 0.4)' : 'rgba(148, 163, 184, 0.3)'}`
              }}>
                {liveStream ? `LIVE RUNTIME 3s • ${lastSyncedAt || 'Syncing'}` : 'STREAM PAUSED'}
              </span>
            </h1>
            <p style={{ margin: '4px 0 0 0', fontSize: '0.82rem', color: '#94a3b8' }}>
              Active SQLite WAL Runtime Engine • Live Reads/Writes across Alerts, KRL Events, Recipients, SMS & Auth Audit Trails
            </p>
          </div>

          <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
            <button
              onClick={() => setLiveStream(prev => !prev)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '0.55rem 0.95rem',
                background: liveStream ? 'rgba(16, 185, 129, 0.18)' : 'rgba(30, 41, 59, 0.8)',
                color: liveStream ? '#34d399' : '#cbd5e1',
                border: `1px solid ${liveStream ? 'rgba(16, 185, 129, 0.4)' : 'rgba(255, 255, 255, 0.1)'}`,
                borderRadius: '8px',
                fontSize: '0.82rem',
                fontWeight: '600',
                cursor: 'pointer'
              }}
            >
              <MdAutorenew size={16} /> {liveStream ? 'Live 3s Stream: ON' : 'Live 3s Stream: OFF'}
            </button>

            <button
              onClick={handleRunLivePipelineScan}
              disabled={loading}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '0.55rem 0.95rem',
                background: 'linear-gradient(135deg, #059669 0%, #047857 100%)',
                color: '#ffffff',
                border: 'none',
                borderRadius: '8px',
                fontSize: '0.82rem',
                fontWeight: '600',
                cursor: 'pointer'
              }}
            >
              <MdPlayArrow size={17} /> Trigger Live Scan → DB Write
            </button>

            <button
              onClick={handleBenchmarkWrite}
              disabled={loading}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '0.55rem 1rem',
                background: 'linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)',
                color: '#ffffff',
                border: 'none',
                borderRadius: '8px',
                fontSize: '0.82rem',
                fontWeight: '600',
                cursor: 'pointer',
                boxShadow: '0 4px 12px rgba(37, 99, 235, 0.3)'
              }}
            >
              <MdFlashOn size={16} /> Execute Live SQL Write
            </button>

            <button
              onClick={refreshAll}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '0.55rem 0.95rem',
                background: 'rgba(30, 41, 59, 0.8)',
                color: '#cbd5e1',
                border: '1px solid rgba(255, 255, 255, 0.1)',
                borderRadius: '8px',
                fontSize: '0.82rem',
                cursor: 'pointer'
              }}
            >
              <MdRefresh size={16} /> Refresh Now
            </button>
          </div>
        </div>

        {/* Write Confirmation Card */}
        {benchmarkResult && (
          <div style={{
            background: 'rgba(16, 185, 129, 0.15)',
            border: '1px solid rgba(16, 185, 129, 0.4)',
            borderRadius: '10px',
            padding: '0.9rem 1rem',
            marginBottom: '1.25rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '0.5rem'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
              <MdCheckCircle size={22} color="#10b981" />
              <div>
                <div style={{ fontWeight: '700', fontSize: '0.88rem', color: '#34d399' }}>
                  {benchmarkResult.message}
                </div>
                <div style={{ fontSize: '0.75rem', color: '#a7f3d0' }}>
                  Transaction / Ref: #{benchmarkResult.transaction_id} • Timestamp: {benchmarkResult.timestamp}
                </div>
              </div>
            </div>
            <div style={{ fontSize: '0.72rem', color: '#6ee7b7', background: 'rgba(16, 185, 129, 0.2)', padding: '4px 8px', borderRadius: '6px' }}>
              WAL Disk Persistence Active: landxai_database.sqlite
            </div>
          </div>
        )}

        {/* Top 4 KPI Metric Cards */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '1rem', marginBottom: '1.5rem' }}>
          <div style={{ background: 'rgba(15, 23, 42, 0.85)', border: '1px solid rgba(255, 255, 255, 0.08)', borderRadius: '12px', padding: '1.15rem' }}>
            <div style={{ fontSize: '0.75rem', color: '#94a3b8', textTransform: 'uppercase', fontWeight: '700' }}>Runtime Engine</div>
            <div style={{ fontSize: '1.2rem', fontWeight: '800', color: '#60a5fa', marginTop: '4px' }}>
              SQLite ({stats?.journal_mode || 'WAL'})
            </div>
            <div style={{ fontSize: '0.72rem', color: '#10b981', marginTop: '6px', display: 'flex', alignItems: 'center', gap: '4px' }}>
              <span style={{ width: '6px', height: '6px', borderRadius: '50%', background: '#10b981' }}></span> {stats?.runtime_mode || 'LIVE_SYNCHRONOUS_WAL'}
            </div>
          </div>

          <div style={{ background: 'rgba(15, 23, 42, 0.85)', border: '1px solid rgba(255, 255, 255, 0.08)', borderRadius: '12px', padding: '1.15rem' }}>
            <div style={{ fontSize: '0.75rem', color: '#94a3b8', textTransform: 'uppercase', fontWeight: '700' }}>Active Tables</div>
            <div style={{ fontSize: '1.6rem', fontWeight: '800', color: '#ffffff', marginTop: '4px' }}>
              {stats?.total_tables || 7} <span style={{ fontSize: '0.9rem', color: '#94a3b8', fontWeight: '500' }}>Tables</span>
            </div>
            <div style={{ fontSize: '0.72rem', color: '#94a3b8', marginTop: '4px' }}>Alerts, KRL, Recipients, SMS, Users</div>
          </div>

          <div style={{ background: 'rgba(15, 23, 42, 0.85)', border: '1px solid rgba(255, 255, 255, 0.08)', borderRadius: '12px', padding: '1.15rem' }}>
            <div style={{ fontSize: '0.75rem', color: '#94a3b8', textTransform: 'uppercase', fontWeight: '700' }}>Total Stored Records</div>
            <div style={{ fontSize: '1.6rem', fontWeight: '800', color: '#34d399', marginTop: '4px' }}>
              {stats?.total_records_stored || 0}
            </div>
            <div style={{ fontSize: '0.72rem', color: '#94a3b8', marginTop: '4px' }}>{stats?.total_write_transactions || 0} total SQL write tx</div>
          </div>

          <div style={{ background: 'rgba(15, 23, 42, 0.85)', border: '1px solid rgba(255, 255, 255, 0.08)', borderRadius: '12px', padding: '1.15rem' }}>
            <div style={{ fontSize: '0.75rem', color: '#94a3b8', textTransform: 'uppercase', fontWeight: '700' }}>Physical Storage Size</div>
            <div style={{ fontSize: '1.6rem', fontWeight: '800', color: '#f59e0b', marginTop: '4px' }}>
              {stats?.database_size_kb || 0} <span style={{ fontSize: '0.9rem', color: '#94a3b8', fontWeight: '500' }}>KB</span>
            </div>
            <div style={{ fontSize: '0.72rem', color: '#94a3b8', marginTop: '4px' }}>Direct disk persistence verified</div>
          </div>
        </div>

        {/* Main Grid: Table Viewer & Live Transaction Log */}
        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '1.5rem', marginBottom: '1.5rem' }}>
          {/* Left: Table Record Explorer */}
          <div style={{ background: 'rgba(15, 23, 42, 0.85)', border: '1px solid rgba(255, 255, 255, 0.08)', borderRadius: '12px', padding: '1.25rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem', flexWrap: 'wrap', gap: '0.75rem' }}>
              <div style={{ fontWeight: '700', fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
                <MdTableChart color="#3b82f6" /> Live Table Explorer
              </div>

              <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
                {TABLES_LIST.map((t) => (
                  <button
                    key={t}
                    onClick={() => setSelectedTable(t)}
                    style={{
                      padding: '4px 10px',
                      borderRadius: '6px',
                      fontSize: '0.74rem',
                      fontWeight: selectedTable === t ? '700' : '500',
                      background: selectedTable === t ? '#2563eb' : 'rgba(30, 41, 59, 0.8)',
                      color: selectedTable === t ? '#ffffff' : '#94a3b8',
                      border: '1px solid rgba(255, 255, 255, 0.1)',
                      cursor: 'pointer'
                    }}
                  >
                    {t} ({stats?.table_record_counts?.[t] || 0})
                  </button>
                ))}
              </div>
            </div>

            <div style={{ overflowX: 'auto', maxHeight: '380px', overflowY: 'auto' }}>
              {tableData.length === 0 ? (
                <div style={{ padding: '2rem', textAlign: 'center', color: '#64748b', fontSize: '0.85rem' }}>
                  No records found in table `{selectedTable}`.
                </div>
              ) : (
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.77rem' }}>
                  <thead>
                    <tr style={{ background: 'rgba(30, 41, 59, 0.95)', color: '#cbd5e1', textAlign: 'left' }}>
                      {Object.keys(tableData[0]).map((col) => (
                        <th key={col} style={{ padding: '8px 10px', borderBottom: '1px solid rgba(255, 255, 255, 0.1)', whiteSpace: 'nowrap' }}>
                          {col}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {tableData.map((row, idx) => (
                      <tr key={idx} style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.05)', background: idx % 2 === 0 ? 'transparent' : 'rgba(255, 255, 255, 0.02)' }}>
                        {Object.entries(row).map(([k, v], cellIdx) => (
                          <td key={cellIdx} style={{ padding: '8px 10px', color: '#e2e8f0', maxWidth: '280px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={String(v ?? '')}>
                            {k === 'password_hash' ? '••••••••' : String(v ?? '')}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>

          {/* Right: Live Transaction Log */}
          <div style={{ background: 'rgba(15, 23, 42, 0.85)', border: '1px solid rgba(255, 255, 255, 0.08)', borderRadius: '12px', padding: '1.25rem' }}>
            <div style={{ fontWeight: '700', fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '1rem' }}>
              <MdHistory color="#10b981" /> Live Write Transaction Stream
            </div>

            <div style={{ maxHeight: '380px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {transactions.map((tx) => (
                <div
                  key={tx.id}
                  style={{
                    background: 'rgba(2, 6, 23, 0.65)',
                    border: '1px solid rgba(255, 255, 255, 0.06)',
                    borderRadius: '8px',
                    padding: '8px 10px',
                    fontSize: '0.75rem'
                  }}
                >
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{
                      padding: '2px 6px',
                      borderRadius: '4px',
                      fontWeight: '700',
                      fontSize: '0.65rem',
                      background: tx.operation === 'INSERT' ? 'rgba(16, 185, 129, 0.2)' : 'rgba(59, 130, 246, 0.2)',
                      color: tx.operation === 'INSERT' ? '#34d399' : '#60a5fa'
                    }}>
                      #{tx.id} {tx.operation}
                    </span>
                    <span style={{ color: '#64748b', fontSize: '0.68rem' }}>
                      {tx.timestamp ? new Date(tx.timestamp).toLocaleTimeString() : ''}
                    </span>
                  </div>
                  <div style={{ marginTop: '4px', color: '#cbd5e1', fontWeight: '600' }}>
                    Table: <span style={{ color: '#93c5fd' }}>{tx.table_name}</span> (ID: {tx.record_id})
                  </div>
                  <div style={{ color: '#94a3b8', fontSize: '0.7rem', marginTop: '2px' }}>
                    {tx.details}
                  </div>
                  <div style={{ color: '#64748b', fontSize: '0.65rem', marginTop: '3px' }}>
                    Latency: {tx.execution_time_ms} ms
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Bottom: Live Runtime Read-Only SQL Query Console */}
        <div style={{ background: 'rgba(15, 23, 42, 0.85)', border: '1px solid rgba(255, 255, 255, 0.08)', borderRadius: '12px', padding: '1.25rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem', marginBottom: '0.85rem' }}>
            <div style={{ fontWeight: '700', fontSize: '1rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <MdCode color="#a78bfa" /> Live Runtime SQL Console (Read-Only SELECT / PRAGMA)
            </div>
            <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap' }}>
              {PRESET_QUERIES.map((pq) => (
                <button
                  key={pq.label}
                  onClick={() => { setSqlInput(pq.sql); handleExecuteSql(pq.sql); }}
                  style={{
                    padding: '4px 10px',
                    borderRadius: '6px',
                    fontSize: '0.74rem',
                    background: 'rgba(30, 41, 59, 0.9)',
                    color: '#c4b5fd',
                    border: '1px solid rgba(167, 139, 250, 0.25)',
                    cursor: 'pointer'
                  }}
                >
                  {pq.label}
                </button>
              ))}
            </div>
          </div>

          <div style={{ display: 'flex', gap: '0.75rem', marginBottom: '0.9rem' }}>
            <input
              type="text"
              value={sqlInput}
              onChange={(e) => setSqlInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleExecuteSql()}
              style={{
                flex: 1,
                padding: '0.6rem 0.9rem',
                borderRadius: '8px',
                background: 'rgba(2, 6, 23, 0.85)',
                border: '1px solid rgba(255, 255, 255, 0.14)',
                color: '#f8fafc',
                fontFamily: 'JetBrains Mono, monospace',
                fontSize: '0.8rem'
              }}
              placeholder="SELECT * FROM alerts ORDER BY id DESC LIMIT 15;"
            />
            <button
              onClick={() => handleExecuteSql()}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                padding: '0.6rem 1.2rem',
                borderRadius: '8px',
                background: '#7c3aed',
                color: '#ffffff',
                border: 'none',
                fontWeight: '700',
                fontSize: '0.82rem',
                cursor: 'pointer'
              }}
            >
              <MdPlayArrow size={17} /> Run SQL
            </button>
          </div>

          {sqlError && (
            <div style={{ padding: '0.65rem 0.9rem', borderRadius: '8px', background: 'rgba(239, 68, 68, 0.15)', border: '1px solid rgba(239, 68, 68, 0.4)', color: '#fca5a5', fontSize: '0.8rem', marginBottom: '0.75rem' }}>
              {sqlError}
            </div>
          )}

          {sqlResult && (
            <div>
              <div style={{ fontSize: '0.74rem', color: '#94a3b8', marginBottom: '0.5rem' }}>
                Returned <strong style={{ color: '#34d399' }}>{sqlResult.row_count}</strong> rows in <strong>{sqlResult.execution_time_ms} ms</strong>
              </div>
              <div style={{ overflowX: 'auto', maxHeight: '260px', overflowY: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.76rem' }}>
                  <thead>
                    <tr style={{ background: 'rgba(30, 41, 59, 0.95)', color: '#cbd5e1', textAlign: 'left' }}>
                      {sqlResult.columns.map((c) => (
                        <th key={c} style={{ padding: '7px 10px', borderBottom: '1px solid rgba(255, 255, 255, 0.1)', whiteSpace: 'nowrap' }}>{c}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {sqlResult.rows.map((r, i) => (
                      <tr key={i} style={{ borderBottom: '1px solid rgba(255, 255, 255, 0.05)' }}>
                        {sqlResult.columns.map((c) => (
                          <td key={c} style={{ padding: '7px 10px', color: '#e2e8f0', maxWidth: '280px', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }} title={String(r[c] ?? '')}>
                            {c === 'password_hash' ? '••••••••' : String(r[c] ?? '')}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default DatabaseAdmin;
