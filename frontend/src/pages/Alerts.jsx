import React, { useState, useEffect } from 'react';
import { alertApi, earlyWarningApi } from '../services/mlApi';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import {
  MdNotifications, MdWarning, MdSend, MdLocationOn,
  MdTimeline, MdWaterDrop, MdForest, MdLocationCity,
  MdCheckCircle, MdPhone, MdRefresh, MdAddCircle,
  MdTune, MdPlayArrow, MdSensors, MdSecurity, MdRestartAlt,
  MdPersonAdd, MdDelete
} from 'react-icons/md';

// Custom marker icon creation based on alert severity
const createAlertIcon = (severity) => {
  const color = severity === 'CRITICAL' ? '#b91c1c' :
                severity === 'HIGH' ? '#dc2626' :
                severity === 'MEDIUM' ? '#d97706' : '#2563eb';

  return L.divIcon({
    className: 'custom-alert-pin',
    html: `<div style="
      background-color: ${color};
      width: 24px;
      height: 24px;
      border-radius: 50%;
      border: 3px solid white;
      box-shadow: 0 2px 5px rgba(0,0,0,0.4);
      display: flex;
      align-items: center;
      justify-content: center;
      color: white;
      font-size: 11px;
      font-weight: bold;
    ">!</div>`,
    iconSize: [24, 24],
    iconAnchor: [12, 12]
  });
};

// Component to smoothly pan the map to selected alert
const MapRecenter = ({ center }) => {
  const map = useMap();
  useEffect(() => {
    if (center) {
      map.setView(center, 12, { animate: true });
    }
  }, [center, map]);
  return null;
};

const Alerts = () => {
  const [alerts, setAlerts] = useState([]);
  const [stats, setStats] = useState(null);
  const [selectedAlert, setSelectedAlert] = useState(null);
  const [recipients, setRecipients] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [activeTab, setActiveTab] = useState('early-warning'); // 'early-warning', 'alerts', 'notifications', 'recipients'
  const [loading, setLoading] = useState(false);

  // Phase 14 Early Warning States
  const [ewRules, setEwRules] = useState([]);
  const [ewTriggers, setEwTriggers] = useState([]);
  const [ewMetrics, setEwMetrics] = useState(null);
  const [isScanning, setIsScanning] = useState(false);
  const [ewFilterStatus, setEwFilterStatus] = useState('ALL');
  const [ewFilterSeverity, setEwFilterSeverity] = useState('ALL');
  const [editingRuleId, setEditingRuleId] = useState(null);
  const [ruleEditValues, setRuleEditValues] = useState({});
  const [scanMessage, setScanMessage] = useState(null);

  // Early Warning Simulation Modal State
  const [showSimModal, setShowSimModal] = useState(false);
  const [simLocationName, setSimLocationName] = useState('Sarjapur-Attibele Growth Corridor');
  const [simRisk, setSimRisk] = useState(0.88);
  const [simClass, setSimClass] = useState('Cropland');
  const [simTargetClass, setSimTargetClass] = useState('Built-up');
  const [simRuleId, setSimRuleId] = useState('RULE-04-AGRICULTURE-CONVERSION');
  const [isSimulating, setIsSimulating] = useState(false);
  const [simResult, setSimResult] = useState(null);

  // Test Alert Dialog state (Module 19)
  const [showTestModal, setShowTestModal] = useState(false);
  const [testType, setTestType] = useState('WATER_BODY_REDUCTION');
  const [testSeverity, setTestSeverity] = useState('HIGH');
  const [testLocationName, setTestLocationName] = useState('Bellandur-Varthur Wetland Complex');
  const [testLat, setTestLat] = useState(12.9362);
  const [testLon, setTestLon] = useState(77.6741);
  const [testArea, setTestArea] = useState(1.85);
  const [isSubmittingTest, setIsSubmittingTest] = useState(false);

  // Manual Recipient Management States
  const [showAddRecipientModal, setShowAddRecipientModal] = useState(false);
  const [newRecName, setNewRecName] = useState('');
  const [newRecPhone, setNewRecPhone] = useState('');
  const [newRecRole, setNewRecRole] = useState('Field Officer / Inspector');
  const [newRecArea, setNewRecArea] = useState('Bengaluru Urban');
  const [newRecLat, setNewRecLat] = useState(12.9716);
  const [newRecLon, setNewRecLon] = useState(77.5946);
  const [newRecAlertTypes, setNewRecAlertTypes] = useState([
    'WATER_BODY_REDUCTION',
    'VEGETATION_LOSS',
    'URBAN_EXPANSION',
    'AGRICULTURE_CONVERSION',
    'HIGH_TRANSFORMATION_RISK'
  ]);
  const [isSubmittingRecipient, setIsSubmittingRecipient] = useState(false);
  const [sendingTestRecId, setSendingTestRecId] = useState(null);

  // Minute-by-Minute Statewide Zone Monitoring States
  const [zonesStatus, setZonesStatus] = useState(null);
  const [selectedDivision, setSelectedDivision] = useState('ALL');
  const [isAutoMonitoring, setIsAutoMonitoring] = useState(true);
  const [secondsUntilNextScan, setSecondsUntilNextScan] = useState(60);
  const [isScanningZones, setIsScanningZones] = useState(false);
  const [zoneActivityLogs, setZoneActivityLogs] = useState([
    { timestamp: '15:20:00', division: 'Bengaluru Division', message: 'Bellandur-Varthur Wetland Basin under continuous multi-temporal surveillance.', level: 'HIGH' },
    { timestamp: '15:19:00', division: 'Mysuru Division', message: 'Chamundi Foothills & KRS Catchment scan complete. 0 new violations.', level: 'NORMAL' },
    { timestamp: '15:18:00', division: 'Belagavi Division', message: 'Dandeli Western Ghats Buffer scan complete. Eco-sensitive watch active.', level: 'CRITICAL' },
    { timestamp: '15:17:00', division: 'Kalaburagi Division', message: 'Ballari Iron Ore Mining Frontier scan complete. High transformation risk active.', level: 'CRITICAL' }
  ]);

  useEffect(() => {
    loadAllData();
  }, []);

  // Minute-by-Minute Automated Timer
  useEffect(() => {
    let interval = null;
    if (isAutoMonitoring) {
      interval = setInterval(() => {
        setSecondsUntilNextScan((prev) => {
          if (prev <= 1) {
            handleScanAllZones(false);
            return 60;
          }
          return prev - 1;
        });
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [isAutoMonitoring]);

  const handleScanAllZones = async (manual = false) => {
    try {
      setIsScanningZones(true);
      const [res, alertsData, statsData, notifData] = await Promise.all([
        alertApi.scanZones(),
        alertApi.getAll(),
        alertApi.getStats(),
        alertApi.getNotifications()
      ]);
      if (res?.zones) setZonesStatus(res.zones);
      setAlerts(alertsData);
      setStats(statsData);
      setNotifications(notifData);
      
      const nowStr = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
      const newEntry = {
        timestamp: nowStr,
        division: 'All Karnataka Zones',
        message: manual 
          ? `Manual Statewide Zone Scan executed. Evaluated Bengaluru, Mysuru, Belagavi, and Kalaburagi divisions.`
          : `Minute-to-minute automated scan complete across all 4 zones. Real-time satellite & ground telemetry verified.`,
        level: 'NORMAL'
      };
      setZoneActivityLogs(prev => [newEntry, ...prev.slice(0, 15)]);
    } catch (err) {
      console.error('Failed to execute zone scan:', err);
    } finally {
      setIsScanningZones(false);
    }
  };

  const loadAllData = async () => {
    try {
      setLoading(true);
      const [alertsData, statsData, recData, notifData, rulesData, triggersData, metricsData, zonesData] = await Promise.all([
        alertApi.getAll(),
        alertApi.getStats(),
        alertApi.getRecipients(),
        alertApi.getNotifications(),
        earlyWarningApi.getRules(),
        earlyWarningApi.getTriggers(),
        earlyWarningApi.getMetrics(),
        alertApi.getZonesStatus().catch(() => null)
      ]);
      setAlerts(alertsData);
      setStats(statsData);
      setRecipients(recData);
      setNotifications(notifData);
      setEwRules(rulesData);
      setEwTriggers(triggersData);
      setEwMetrics(metricsData);
      if (zonesData) setZonesStatus(zonesData);

      if (alertsData.length > 0 && !selectedAlert) {
        setSelectedAlert(alertsData[0]);
      }
    } catch (err) {
      console.error('Failed to load alert and early warning data:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAcknowledge = async (id) => {
    try {
      const updated = await alertApi.acknowledge(id);
      setAlerts(alerts.map(a => a.id === id ? updated : a));
      if (selectedAlert?.id === id) setSelectedAlert(updated);
    } catch (err) {
      console.error('Failed to acknowledge alert:', err);
    }
  };

  const handleResolve = async (id) => {
    try {
      const updated = await alertApi.resolve(id);
      setAlerts(alerts.map(a => a.id === id ? updated : a));
      if (selectedAlert?.id === id) setSelectedAlert(updated);
    } catch (err) {
      console.error('Failed to resolve alert:', err);
    }
  };

  // Phase 14: Network Scan Evaluator
  const handleRunNetworkScan = async (forceReevaluate = true) => {
    try {
      setIsScanning(true);
      setScanMessage(null);
      const summary = await earlyWarningApi.evaluate({
        study_area: 'Bengaluru Urban',
        horizon_years: 3,
        model_name: 'ensemble',
        force_reevaluate: forceReevaluate,
        send_sms: true
      });
      setScanMessage({
        type: 'success',
        text: `Network Scan Complete: Evaluated ${summary.evaluated_stations} stations and ${summary.evaluated_hotspots} hotspots. Identified ${summary.new_triggers_count} new warning triggers (${summary.alerts_generated} SMS notifications dispatched). Suppressed ${summary.deduplicated_count} under cooldown.`
      });
      await loadAllData();
    } catch (err) {
      console.error('Failed to run early warning scan:', err);
      setScanMessage({
        type: 'error',
        text: `Scan Error: ${err.response?.data?.detail || err.message}`
      });
    } finally {
      setIsScanning(false);
    }
  };

  // Phase 14: Trigger Acknowledge / Resolve
  const handleAcknowledgeTrigger = async (triggerId) => {
    try {
      const updated = await earlyWarningApi.acknowledgeTrigger(triggerId);
      setEwTriggers(ewTriggers.map(t => t.trigger_id === triggerId ? updated : t));
    } catch (err) {
      console.error('Failed to acknowledge trigger:', err);
    }
  };

  const handleResolveTrigger = async (triggerId) => {
    try {
      const updated = await earlyWarningApi.resolveTrigger(triggerId);
      setEwTriggers(ewTriggers.map(t => t.trigger_id === triggerId ? updated : t));
    } catch (err) {
      console.error('Failed to resolve trigger:', err);
    }
  };

  // Phase 14: Rule Update
  const startEditRule = (rule) => {
    setEditingRuleId(rule.rule_id);
    setRuleEditValues({
      min_risk_score: rule.thresholds.min_risk_score,
      min_confidence: rule.thresholds.min_confidence,
      min_persistence: rule.thresholds.min_persistence,
      cooldown_days: rule.cooldown_days,
      is_active: rule.is_active
    });
  };

  const handleSaveRule = async (ruleId) => {
    try {
      await earlyWarningApi.updateRule(ruleId, {
        is_active: ruleEditValues.is_active,
        cooldown_days: parseInt(ruleEditValues.cooldown_days),
        thresholds: {
          min_risk_score: parseFloat(ruleEditValues.min_risk_score),
          min_confidence: parseFloat(ruleEditValues.min_confidence),
          min_persistence: parseInt(ruleEditValues.min_persistence),
        }
      });
      setEditingRuleId(null);
      await loadAllData();
    } catch (err) {
      console.error('Failed to update rule:', err);
      alert('Error updating rule: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleResetRules = async () => {
    if (!window.confirm('Reset all early warning rules to factory default thresholds?')) return;
    try {
      await earlyWarningApi.resetRules();
      await loadAllData();
      alert('Early warning rules reset to factory defaults.');
    } catch (err) {
      console.error('Failed to reset rules:', err);
    }
  };

  // Phase 14: Simulate Trigger
  const handleSimulateTrigger = async (e) => {
    e.preventDefault();
    try {
      setIsSimulating(true);
      setSimResult(null);
      const res = await earlyWarningApi.simulate({
        custom_location_name: simLocationName,
        risk_score: parseFloat(simRisk),
        current_class: simClass,
        target_class: simTargetClass,
        rule_id: simRuleId,
        send_sms: true
      });
      setSimResult(res);
      await loadAllData();
    } catch (err) {
      console.error('Simulation error:', err);
      alert('Simulation error: ' + (err.response?.data?.detail || err.message));
    } finally {
      setIsSimulating(false);
    }
  };

  const handleTriggerTestAlert = async (e) => {
    e.preventDefault();
    try {
      setIsSubmittingTest(true);
      const res = await alertApi.testAlert({
        alertType: testType,
        severity: testSeverity,
        latitude: parseFloat(testLat),
        longitude: parseFloat(testLon),
        affectedArea: parseFloat(testArea),
        observationStart: '2023-01-01',
        observationEnd: '2026-01-01',
        locationName: testLocationName
      });
      setShowTestModal(false);
      await loadAllData();
      setSelectedAlert(res);
    } catch (err) {
      console.error('Failed to trigger test alert:', err);
      alert('Error triggering test alert: ' + (err.response?.data?.detail || err.message));
    } finally {
      setIsSubmittingTest(false);
    }
  };

  const handleAddRecipient = async (e) => {
    e.preventDefault();
    if (!newRecPhone.trim() || !newRecName.trim()) {
      alert('Please enter both recipient name and mobile phone number.');
      return;
    }
    try {
      setIsSubmittingRecipient(true);
      await alertApi.createRecipient({
        name: newRecName.trim(),
        role: newRecRole.trim() || 'Field Officer',
        phoneNumber: newRecPhone.trim(),
        area: newRecArea.trim() || 'Bengaluru Urban',
        latitude: parseFloat(newRecLat) || 12.9716,
        longitude: parseFloat(newRecLon) || 77.5946,
        alertTypes: newRecAlertTypes.length > 0 ? newRecAlertTypes : ['ALL'],
        isActive: true,
        isVerified: true
      });
      setShowAddRecipientModal(false);
      setNewRecName('');
      setNewRecPhone('');
      await loadAllData();
      alert('Mobile number & recipient successfully registered! It is now active for receiving real-time SMS alerts and direct tests.');
    } catch (err) {
      console.error('Failed to add recipient:', err);
      alert('Error adding recipient: ' + (err.response?.data?.detail || err.message));
    } finally {
      setIsSubmittingRecipient(false);
    }
  };

  const handleDeleteRecipient = async (recId, recName) => {
    if (!window.confirm(`Are you sure you want to delete recipient "${recName}"?`)) return;
    try {
      await alertApi.deleteRecipient(recId);
      await loadAllData();
    } catch (err) {
      console.error('Failed to delete recipient:', err);
      alert('Error deleting recipient: ' + (err.response?.data?.detail || err.message));
    }
  };

  const handleSendTestToRecipient = async (recId, recName, phoneNum) => {
    try {
      setSendingTestRecId(recId);
      const res = await alertApi.sendTestToRecipient(recId);
      await loadAllData();
      alert(`Test SMS sent successfully to ${recName} (${phoneNum}) via Realme USB Physical SIM! Msg ID: ${res.sms_result?.provider_message_id || 'OK'}`);
    } catch (err) {
      console.error('Failed to dispatch test SMS:', err);
      alert('Failed to dispatch SMS: ' + (err.response?.data?.detail || err.message));
    } finally {
      setSendingTestRecId(null);
    }
  };

  const toggleAlertType = (type) => {
    if (newRecAlertTypes.includes(type)) {
      setNewRecAlertTypes(newRecAlertTypes.filter(t => t !== type));
    } else {
      setNewRecAlertTypes([...newRecAlertTypes, type]);
    }
  };

  const getSeverityBadgeColor = (severity) => {
    switch (severity) {
      case 'CRITICAL': return { bg: '#fee2e2', text: '#991b1b', border: '#f87171' };
      case 'HIGH': return { bg: '#fef2f2', text: '#b91c1c', border: '#fca5a5' };
      case 'MEDIUM': return { bg: '#fffbeb', text: '#b45309', border: '#fcd34d' };
      default: return { bg: '#eff6ff', text: '#1d4ed8', border: '#93c5fd' };
    }
  };

  const filteredTriggers = ewTriggers.filter(t => {
    if (ewFilterStatus !== 'ALL' && t.status !== ewFilterStatus) return false;
    if (ewFilterSeverity !== 'ALL' && t.severity !== ewFilterSeverity) return false;
    return true;
  });

  const displayedAlerts = alerts.filter(a => {
    if (selectedDivision !== 'ALL' && a.division !== selectedDivision) return false;
    return true;
  });

  const mapCenter = selectedAlert 
    ? [selectedAlert.latitude, selectedAlert.longitude] 
    : selectedDivision === 'Mysuru Division' ? [12.2958, 76.6394]
    : selectedDivision === 'Belagavi Division' ? [15.8497, 74.4977]
    : selectedDivision === 'Kalaburagi Division' ? [15.1430, 76.9210]
    : [13.2000, 76.8000];

  return (
    <div style={{ padding: '24px', maxWidth: '1440px', margin: '0 auto', color: '#1f2937' }}>
      {/* Header Bar */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <div>
          <h1 style={{ fontSize: '26px', fontWeight: 'bold', margin: 0, color: '#111827', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <MdSensors style={{ color: '#dc2626' }} /> Early Warning & Alert Notification System
          </h1>
          <p style={{ margin: '4px 0 0 0', color: '#6b7280', fontSize: '14px' }}>
            Phase 14 Multi-Temporal Early Warning Rule Engine & Module 19 Haversine SMS Dispatch Pipeline
          </p>
        </div>

        <div style={{ display: 'flex', gap: '10px' }}>
          <button
            onClick={() => handleRunNetworkScan(true)}
            disabled={isScanning}
            style={{
              padding: '9px 16px',
              background: isScanning ? '#9ca3af' : '#b91c1c',
              color: '#ffffff',
              borderRadius: '6px',
              border: 'none',
              fontWeight: '600',
              cursor: isScanning ? 'not-allowed' : 'pointer',
              display: 'flex', alignItems: 'center', gap: '6px', fontSize: '13px',
              boxShadow: '0 1px 2px rgba(0,0,0,0.1)'
            }}
          >
            <MdPlayArrow size={18} /> {isScanning ? 'Scanning Network...' : 'Run Network Scan'}
          </button>

          <button
            onClick={() => setShowSimModal(true)}
            style={{
              padding: '9px 16px',
              background: '#4f46e5',
              color: '#ffffff',
              borderRadius: '6px',
              border: 'none',
              fontWeight: '600',
              cursor: 'pointer',
              display: 'flex', alignItems: 'center', gap: '6px', fontSize: '13px',
              boxShadow: '0 1px 2px rgba(0,0,0,0.1)'
            }}
          >
            <MdTune size={18} /> Simulate Scenario
          </button>

          <button
            onClick={() => setShowTestModal(true)}
            style={{
              padding: '9px 16px',
              background: '#1d4ed8',
              color: '#ffffff',
              borderRadius: '6px',
              border: 'none',
              fontWeight: '600',
              cursor: 'pointer',
              display: 'flex', alignItems: 'center', gap: '6px', fontSize: '13px',
              boxShadow: '0 1px 2px rgba(0,0,0,0.1)'
            }}
          >
            <MdAddCircle size={18} /> Direct SMS Test
          </button>

          <button
            onClick={loadAllData}
            style={{
              padding: '9px 14px',
              background: '#ffffff',
              border: '1px solid #d1d5db',
              borderRadius: '6px',
              fontWeight: '600',
              cursor: 'pointer',
              display: 'flex', alignItems: 'center', gap: '6px', fontSize: '13px'
            }}
          >
            <MdRefresh size={18} /> Refresh
          </button>
        </div>
      </div>

      {/* Scan Feedback Banner */}
      {scanMessage && (
        <div style={{
          padding: '12px 16px',
          borderRadius: '8px',
          marginBottom: '20px',
          background: scanMessage.type === 'success' ? '#f0fdf4' : '#fef2f2',
          border: `1px solid ${scanMessage.type === 'success' ? '#bbf7d0' : '#fecaca'}`,
          color: scanMessage.type === 'success' ? '#166534' : '#991b1b',
          fontSize: '13px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center'
        }}>
          <div>{scanMessage.text}</div>
          <button
            onClick={() => setScanMessage(null)}
            style={{ background: 'transparent', border: 'none', cursor: 'pointer', fontWeight: 'bold' }}
          >
            ✕
          </button>
        </div>
      )}

      {/* =========================================================================
          MINUTE-BY-MINUTE STATEWIDE ZONE MONITOR BAR (ALL 4 ZONES)
          ========================================================================= */}
      <div style={{
        background: '#ffffff',
        borderRadius: '10px',
        border: '1px solid #e2e8f0',
        padding: '18px 20px',
        marginBottom: '20px',
        boxShadow: '0 2px 6px rgba(0,0,0,0.04)'
      }}>
        {/* Top Control Bar */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '12px', borderBottom: '1px solid #f1f5f9', paddingBottom: '14px', marginBottom: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <span style={{
              display: 'inline-block',
              width: '10px',
              height: '10px',
              borderRadius: '50%',
              backgroundColor: isAutoMonitoring ? '#10b981' : '#94a3b8',
              boxShadow: isAutoMonitoring ? '0 0 0 3px rgba(16, 185, 129, 0.25)' : 'none'
            }} />
            <div>
              <div style={{ fontWeight: 'bold', fontSize: '15px', color: '#0f172a', display: 'flex', alignItems: 'center', gap: '6px' }}>
                Statewide Real-Time Zone Monitor (All 4 Divisions • 31 Districts)
              </div>
              <div style={{ fontSize: '12px', color: '#64748b' }}>
                {isAutoMonitoring 
                  ? `Automated minute-to-minute cycle active • Next auto-scan in: ` 
                  : `Automated scanning paused • `}
                <strong style={{ color: isAutoMonitoring ? '#059669' : '#64748b' }}>
                  {isAutoMonitoring ? `${secondsUntilNextScan}s` : 'Paused'}
                </strong>
              </div>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
            {/* Division Filter */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <span style={{ fontSize: '12px', color: '#475569', fontWeight: '600' }}>Zone:</span>
              <select
                value={selectedDivision}
                onChange={(e) => setSelectedDivision(e.target.value)}
                style={{
                  padding: '6px 10px',
                  borderRadius: '6px',
                  border: '1px solid #cbd5e1',
                  fontSize: '12px',
                  fontWeight: '600',
                  color: '#1e293b',
                  background: '#f8fafc',
                  cursor: 'pointer'
                }}
              >
                <option value="ALL">All 4 Zones (Statewide)</option>
                <option value="Bengaluru Division">Bengaluru Division (9 Dist)</option>
                <option value="Mysuru Division">Mysuru Division (8 Dist)</option>
                <option value="Belagavi Division">Belagavi Division (7 Dist)</option>
                <option value="Kalaburagi Division">Kalaburagi Division (7 Dist)</option>
              </select>
            </div>

            {/* Instant Scan Button */}
            <button
              onClick={() => handleScanAllZones(true)}
              disabled={isScanningZones}
              style={{
                padding: '7px 14px',
                background: isScanningZones ? '#94a3b8' : '#0284c7',
                color: '#ffffff',
                border: 'none',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: 'bold',
                cursor: isScanningZones ? 'not-allowed' : 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px'
              }}
            >
              <MdRefresh size={16} />
              {isScanningZones ? 'Scanning All Zones...' : 'Scan All Zones Now'}
            </button>

            {/* Pause / Resume Button */}
            <button
              onClick={() => setIsAutoMonitoring(!isAutoMonitoring)}
              style={{
                padding: '7px 14px',
                background: isAutoMonitoring ? '#f1f5f9' : '#10b981',
                color: isAutoMonitoring ? '#334155' : '#ffffff',
                border: isAutoMonitoring ? '1px solid #cbd5e1' : 'none',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: 'bold',
                cursor: 'pointer'
              }}
            >
              {isAutoMonitoring ? '⏸ Pause 1-Min Cycle' : '▶ Resume 1-Min Auto-Scan'}
            </button>
          </div>
        </div>

        {/* 4 Division Status Cards */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '12px' }}>
          {[
            {
              id: 'Bengaluru Division',
              name: 'Bengaluru Division',
              icon: '🏙️',
              districts: '9 Districts (Urban, Rural, Kolar, Tumakuru...)',
              corridors: 'Bellandur Basin, Whitefield, Sarjapur',
              officers: 'Mahendra K. & Nagaraj',
              defaultThreat: 'CRITICAL',
              color: '#dc2626'
            },
            {
              id: 'Mysuru Division',
              name: 'Mysuru Division',
              icon: '🌳',
              districts: '8 Districts (Mysuru, Mandya, Kodagu, Hassan...)',
              corridors: 'Chamundi Foothills, KRS Catchment',
              officers: 'Mysuru Zonal Officer',
              defaultThreat: 'HIGH',
              color: '#d97706'
            },
            {
              id: 'Belagavi Division',
              name: 'Belagavi Division',
              icon: '⛰️',
              districts: '7 Districts (Belagavi, Dharwad, Uttara Kannada...)',
              corridors: 'Dandeli Eco-Buffer, Ghataprabha',
              officers: 'Belagavi Division Inspector',
              defaultThreat: 'CRITICAL',
              color: '#b91c1c'
            },
            {
              id: 'Kalaburagi Division',
              name: 'Kalaburagi Division',
              icon: '🌾',
              districts: '7 Districts (Ballari, Bidar, Raichur, Koppal...)',
              corridors: 'Ballari Mining Frontier, Tungabhadra',
              officers: 'Kalaburagi Regional Controller',
              defaultThreat: 'CRITICAL',
              color: '#7c3aed'
            }
          ].map(div => {
            const zData = zonesStatus?.[div.id];
            const isSelected = selectedDivision === div.id;
            const threat = zData?.threat_level || div.defaultThreat;
            const activeCount = zData?.active_alerts ?? alerts.filter(a => a.division === div.id && a.status === 'ACTIVE').length;

            return (
              <div
                key={div.id}
                onClick={() => setSelectedDivision(selectedDivision === div.id ? 'ALL' : div.id)}
                style={{
                  background: isSelected ? '#f8fafc' : '#ffffff',
                  borderRadius: '8px',
                  border: isSelected ? `2px solid #2563eb` : '1px solid #e2e8f0',
                  padding: '14px',
                  cursor: 'pointer',
                  transition: 'all 0.15s ease-in-out',
                  position: 'relative'
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '6px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                    <span style={{ fontSize: '18px' }}>{div.icon}</span>
                    <strong style={{ fontSize: '13px', color: '#0f172a' }}>{div.name}</strong>
                  </div>
                  <span style={{
                    fontSize: '10px',
                    fontWeight: 'bold',
                    padding: '2px 6px',
                    borderRadius: '4px',
                    background: threat === 'CRITICAL' ? '#fee2e2' : '#fef3c7',
                    color: threat === 'CRITICAL' ? '#991b1b' : '#b45309'
                  }}>
                    {threat}
                  </span>
                </div>

                <div style={{ fontSize: '11px', color: '#64748b', marginBottom: '8px' }}>
                  {div.districts}
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontSize: '11px', borderTop: '1px dashed #f1f5f9', paddingTop: '8px' }}>
                  <span style={{ color: '#475569' }}>
                    Active Alerts: <strong style={{ color: activeCount > 0 ? '#dc2626' : '#16a34a' }}>{activeCount}</strong>
                  </span>
                  <span style={{ color: '#0284c7', fontSize: '10px', fontWeight: '600' }}>
                    {isSelected ? '✓ Filter Applied' : 'Click to Filter'}
                  </span>
                </div>

                <div style={{ fontSize: '10px', color: '#64748b', marginTop: '4px' }}>
                  Officer: <strong>{div.officers}</strong>
                </div>
              </div>
            );
          })}
        </div>

        {/* Live Minute-by-Minute Activity Stream */}
        <div style={{ marginTop: '14px', background: '#f8fafc', borderRadius: '6px', border: '1px solid #f1f5f9', padding: '10px 14px' }}>
          <div style={{ fontSize: '11px', fontWeight: 'bold', color: '#475569', display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
            <span>⏱️ MINUTE-BY-MINUTE TELEMETRY FEED</span>
            <span style={{ color: '#059669' }}>● Auto-polling active (60s)</span>
          </div>
          <div style={{ maxHeight: '64px', overflowY: 'auto', fontSize: '11px', color: '#334155' }}>
            {zoneActivityLogs.slice(0, 3).map((log, i) => (
              <div key={i} style={{ display: 'flex', gap: '8px', padding: '2px 0' }}>
                <span style={{ color: '#64748b', fontFamily: 'monospace' }}>[{log.timestamp}]</span>
                <span style={{ fontWeight: '600', color: '#0284c7' }}>{log.division}:</span>
                <span style={{ color: '#334155' }}>{log.message}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* KPI Overview Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(6, 1fr)', gap: '12px', marginBottom: '24px' }}>
        <div style={{ background: '#ffffff', padding: '14px', borderRadius: '8px', border: '1px solid #e5e7eb' }}>
          <div style={{ fontSize: '11px', color: '#6b7280', fontWeight: 'bold', textTransform: 'uppercase' }}>Active Rules</div>
          <div style={{ fontSize: '22px', fontWeight: 'bold', color: '#111827', marginTop: '2px' }}>
            {ewMetrics ? `${ewMetrics.active_rules} / ${ewMetrics.total_rules}` : '5 / 5'}
          </div>
          <div style={{ fontSize: '11px', color: '#16a34a' }}>Multi-Temporal Rules</div>
        </div>

        <div style={{ background: '#ffffff', padding: '14px', borderRadius: '8px', border: '1px solid #e5e7eb' }}>
          <div style={{ fontSize: '11px', color: '#6b7280', fontWeight: 'bold', textTransform: 'uppercase' }}>Active Triggers</div>
          <div style={{ fontSize: '22px', fontWeight: 'bold', color: '#b91c1c', marginTop: '2px' }}>
            {ewMetrics?.active_triggers ?? 0}
          </div>
          <div style={{ fontSize: '11px', color: '#ef4444' }}>{ewMetrics?.critical_triggers ?? 0} Critical Tier</div>
        </div>

        <div style={{ background: '#ffffff', padding: '14px', borderRadius: '8px', border: '1px solid #e5e7eb' }}>
          <div style={{ fontSize: '11px', color: '#6b7280', fontWeight: 'bold', textTransform: 'uppercase' }}>Warning Area</div>
          <div style={{ fontSize: '22px', fontWeight: 'bold', color: '#d97706', marginTop: '2px' }}>
            {ewMetrics?.total_area_under_warning_ha ?? 0} ha
          </div>
          <div style={{ fontSize: '11px', color: '#64748b' }}>Under Spatial Watch</div>
        </div>

        <div style={{ background: '#ffffff', padding: '14px', borderRadius: '8px', border: '1px solid #e5e7eb' }}>
          <div style={{ fontSize: '11px', color: '#6b7280', fontWeight: 'bold', textTransform: 'uppercase' }}>Module 19 Alerts</div>
          <div style={{ fontSize: '22px', fontWeight: 'bold', color: '#0284c7', marginTop: '2px' }}>
            {stats?.total_alerts ?? 0}
          </div>
          <div style={{ fontSize: '11px', color: '#0369a1' }}>{stats?.active_alerts ?? 0} Active Alerts</div>
        </div>

        <div style={{ background: '#ffffff', padding: '14px', borderRadius: '8px', border: '1px solid #e5e7eb' }}>
          <div style={{ fontSize: '11px', color: '#6b7280', fontWeight: 'bold', textTransform: 'uppercase' }}>SMS Delivered</div>
          <div style={{ fontSize: '22px', fontWeight: 'bold', color: '#7c3aed', marginTop: '2px' }}>
            {stats?.simulated_sms_count ?? 0}
          </div>
          <div style={{ fontSize: '11px', color: '#64748b' }}>Simulated & Verified</div>
        </div>

        <div style={{ background: '#ffffff', padding: '14px', borderRadius: '8px', border: '1px solid #e5e7eb' }}>
          <div style={{ fontSize: '11px', color: '#6b7280', fontWeight: 'bold', textTransform: 'uppercase' }}>Authorized Recipient</div>
          <div style={{ fontSize: '18px', fontWeight: 'bold', color: '#059669', marginTop: '5px' }}>
            Mahendra K.
          </div>
          <div style={{ fontSize: '11px', color: '#64748b' }}>Haversine Nearest Officer</div>
        </div>
      </div>

      {/* Tab Navigation */}
      <div style={{ display: 'flex', gap: '8px', borderBottom: '1px solid #e5e7eb', marginBottom: '20px' }}>
        <button
          onClick={() => setActiveTab('early-warning')}
          style={{
            padding: '10px 18px',
            borderBottom: activeTab === 'early-warning' ? '2px solid #b91c1c' : '2px solid transparent',
            color: activeTab === 'early-warning' ? '#b91c1c' : '#4b5563',
            fontWeight: '600',
            background: 'transparent',
            borderTop: 'none', borderLeft: 'none', borderRight: 'none',
            cursor: 'pointer',
            fontSize: '14px',
            display: 'flex', alignItems: 'center', gap: '8px'
          }}
        >
          <MdSensors size={18} /> Early Warning Engine & Triggers (Phase 14)
        </button>

        <button
          onClick={() => setActiveTab('alerts')}
          style={{
            padding: '10px 18px',
            borderBottom: activeTab === 'alerts' ? '2px solid #1d4ed8' : '2px solid transparent',
            color: activeTab === 'alerts' ? '#1d4ed8' : '#4b5563',
            fontWeight: '600',
            background: 'transparent',
            borderTop: 'none', borderLeft: 'none', borderRight: 'none',
            cursor: 'pointer',
            fontSize: '14px',
            display: 'flex', alignItems: 'center', gap: '8px'
          }}
        >
          <MdLocationOn size={18} /> GIS Map & Alerts ({displayedAlerts.length})
        </button>

        <button
          onClick={() => setActiveTab('notifications')}
          style={{
            padding: '10px 18px',
            borderBottom: activeTab === 'notifications' ? '2px solid #1d4ed8' : '2px solid transparent',
            color: activeTab === 'notifications' ? '#1d4ed8' : '#4b5563',
            fontWeight: '600',
            background: 'transparent',
            borderTop: 'none', borderLeft: 'none', borderRight: 'none',
            cursor: 'pointer',
            fontSize: '14px',
            display: 'flex', alignItems: 'center', gap: '8px'
          }}
        >
          <MdSend size={18} /> SMS Notifications Audit ({notifications.length})
        </button>

        <button
          onClick={() => setActiveTab('recipients')}
          style={{
            padding: '10px 18px',
            borderBottom: activeTab === 'recipients' ? '2px solid #1d4ed8' : '2px solid transparent',
            color: activeTab === 'recipients' ? '#1d4ed8' : '#4b5563',
            fontWeight: '600',
            background: 'transparent',
            borderTop: 'none', borderLeft: 'none', borderRight: 'none',
            cursor: 'pointer',
            fontSize: '14px',
            display: 'flex', alignItems: 'center', gap: '8px'
          }}
        >
          <MdSecurity size={18} /> Authorized Recipients Registry ({recipients.length})
        </button>
      </div>

      {/* =========================================================================
          TAB 1: EARLY WARNING RULE ENGINE & TRIGGER SCANNER (PHASE 14)
          ========================================================================= */}
      {activeTab === 'early-warning' && (
        <div>
          {/* Rules Configuration Header */}
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
            <div>
              <h2 style={{ fontSize: '18px', fontWeight: 'bold', margin: 0, color: '#111827' }}>
                Configurable Multi-Temporal Threshold Rules
              </h2>
              <p style={{ margin: '2px 0 0 0', color: '#6b7280', fontSize: '13px' }}>
                Thresholds linking Risk Prediction (Phase 11) and Hotspot Clusters (Phase 12) to automated SMS dispatch
              </p>
            </div>
            <button
              onClick={handleResetRules}
              style={{
                padding: '7px 12px',
                background: '#ffffff',
                border: '1px solid #d1d5db',
                borderRadius: '6px',
                fontSize: '12px',
                fontWeight: '600',
                cursor: 'pointer',
                display: 'flex', alignItems: 'center', gap: '6px'
              }}
            >
              <MdRestartAlt size={16} /> Reset Default Thresholds
            </button>
          </div>

          {/* 5 Rules Grid */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(270px, 1fr))', gap: '16px', marginBottom: '28px' }}>
            {ewRules.map(rule => {
              const isEditing = editingRuleId === rule.rule_id;
              const sevBadge = getSeverityBadgeColor(rule.severity);

              return (
                <div
                  key={rule.rule_id}
                  style={{
                    background: '#ffffff',
                    borderRadius: '8px',
                    border: '1px solid #e5e7eb',
                    padding: '16px',
                    boxShadow: '0 1px 3px rgba(0,0,0,0.05)',
                    display: 'flex',
                    flexDirection: 'column',
                    justifyContent: 'space-between'
                  }}
                >
                  <div>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '8px' }}>
                      <span style={{ fontSize: '11px', fontWeight: 'bold', color: '#6b7280', letterSpacing: '0.5px' }}>
                        {rule.rule_id}
                      </span>
                      <span style={{
                        padding: '2px 8px',
                        borderRadius: '4px',
                        fontSize: '10px',
                        fontWeight: 'bold',
                        background: sevBadge.bg,
                        color: sevBadge.text,
                        border: `1px solid ${sevBadge.border}`
                      }}>
                        {rule.severity}
                      </span>
                    </div>

                    <h3 style={{ fontSize: '14px', fontWeight: 'bold', margin: '0 0 6px 0', color: '#111827' }}>
                      {rule.name}
                    </h3>
                    <p style={{ fontSize: '12px', color: '#4b5563', margin: '0 0 12px 0', lineHeight: 1.4 }}>
                      {rule.description}
                    </p>

                    <div style={{ background: '#f8fafc', padding: '10px', borderRadius: '6px', fontSize: '11px', color: '#334155', marginBottom: '12px' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                        <span>Target Alert Type:</span>
                        <strong style={{ color: '#0369a1' }}>{rule.alert_type}</strong>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                        <span>Escalation Tier:</span>
                        <strong style={{ color: '#b91c1c' }}>{rule.escalation_tier}</strong>
                      </div>
                      <div style={{ display: 'flex', justifyContent: 'space-between' }}>
                        <span>Cooldown:</span>
                        <strong>{rule.cooldown_days} days</strong>
                      </div>
                    </div>

                    {/* Threshold Parameters */}
                    {isEditing ? (
                      <div style={{ background: '#fef2f2', padding: '10px', borderRadius: '6px', fontSize: '11px', marginBottom: '12px' }}>
                        <div style={{ marginBottom: '6px' }}>
                          <label style={{ display: 'block', fontWeight: 'bold', marginBottom: '2px' }}>Min Risk Score:</label>
                          <input
                            type="number"
                            step="0.05"
                            min="0.1"
                            max="1.0"
                            value={ruleEditValues.min_risk_score}
                            onChange={(e) => setRuleEditValues({ ...ruleEditValues, min_risk_score: e.target.value })}
                            style={{ width: '100%', padding: '4px', borderRadius: '4px', border: '1px solid #cbd5e1' }}
                          />
                        </div>
                        <div style={{ marginBottom: '6px' }}>
                          <label style={{ display: 'block', fontWeight: 'bold', marginBottom: '2px' }}>Min Confidence:</label>
                          <input
                            type="number"
                            step="0.05"
                            min="0.1"
                            max="1.0"
                            value={ruleEditValues.min_confidence}
                            onChange={(e) => setRuleEditValues({ ...ruleEditValues, min_confidence: e.target.value })}
                            style={{ width: '100%', padding: '4px', borderRadius: '4px', border: '1px solid #cbd5e1' }}
                          />
                        </div>
                        <div style={{ marginBottom: '6px' }}>
                          <label style={{ display: 'block', fontWeight: 'bold', marginBottom: '2px' }}>Cooldown (days):</label>
                          <input
                            type="number"
                            min="1"
                            max="30"
                            value={ruleEditValues.cooldown_days}
                            onChange={(e) => setRuleEditValues({ ...ruleEditValues, cooldown_days: e.target.value })}
                            style={{ width: '100%', padding: '4px', borderRadius: '4px', border: '1px solid #cbd5e1' }}
                          />
                        </div>
                        <div>
                          <label style={{ display: 'flex', alignItems: 'center', gap: '6px', cursor: 'pointer' }}>
                            <input
                              type="checkbox"
                              checked={ruleEditValues.is_active}
                              onChange={(e) => setRuleEditValues({ ...ruleEditValues, is_active: e.target.checked })}
                            />
                            <strong>Rule Active</strong>
                          </label>
                        </div>
                      </div>
                    ) : (
                      <div style={{ fontSize: '11px', color: '#4b5563', marginBottom: '12px' }}>
                        <div>• Min Risk Score: <strong>{rule.thresholds.min_risk_score}</strong></div>
                        <div>• Min Confidence: <strong>{rule.thresholds.min_confidence}</strong></div>
                        <div>• Min Persistence: <strong>{rule.thresholds.min_persistence} periods</strong></div>
                        <div>• Status: <strong style={{ color: rule.is_active ? '#16a34a' : '#9ca3af' }}>{rule.is_active ? 'ACTIVE' : 'DISABLED'}</strong></div>
                      </div>
                    )}
                  </div>

                  <div>
                    {isEditing ? (
                      <div style={{ display: 'flex', gap: '6px' }}>
                        <button
                          onClick={() => handleSaveRule(rule.rule_id)}
                          style={{
                            flex: 1, padding: '6px', background: '#16a34a', color: 'white',
                            border: 'none', borderRadius: '4px', fontWeight: 'bold', fontSize: '11px', cursor: 'pointer'
                          }}
                        >
                          Save
                        </button>
                        <button
                          onClick={() => setEditingRuleId(null)}
                          style={{
                            flex: 1, padding: '6px', background: '#f3f4f6', color: '#374151',
                            border: '1px solid #d1d5db', borderRadius: '4px', fontSize: '11px', cursor: 'pointer'
                          }}
                        >
                          Cancel
                        </button>
                      </div>
                    ) : (
                      <button
                        onClick={() => startEditRule(rule)}
                        style={{
                          width: '100%', padding: '6px', background: '#f8fafc', color: '#1e40af',
                          border: '1px solid #cbd5e1', borderRadius: '4px', fontWeight: '600', fontSize: '11px', cursor: 'pointer'
                        }}
                      >
                        Edit Thresholds
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Active Early Warning Triggers Table */}
          <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', padding: '20px' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '16px' }}>
              <div>
                <h3 style={{ fontSize: '16px', fontWeight: 'bold', margin: 0, color: '#111827' }}>
                  Early Warning Trigger Timeline & Multi-Epoch Audit Log
                </h3>
                <p style={{ margin: '2px 0 0 0', color: '#6b7280', fontSize: '12px' }}>
                  Real-time trigger records generated by automated network scans and simulation runs
                </p>
              </div>

              {/* Table Filters */}
              <div style={{ display: 'flex', gap: '10px' }}>
                <select
                  value={ewFilterStatus}
                  onChange={(e) => setEwFilterStatus(e.target.value)}
                  style={{ padding: '6px 10px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '12px' }}
                >
                  <option value="ALL">All Statuses</option>
                  <option value="ACTIVE">ACTIVE</option>
                  <option value="ACKNOWLEDGED">ACKNOWLEDGED</option>
                  <option value="RESOLVED">RESOLVED</option>
                </select>

                <select
                  value={ewFilterSeverity}
                  onChange={(e) => setEwFilterSeverity(e.target.value)}
                  style={{ padding: '6px 10px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '12px' }}
                >
                  <option value="ALL">All Severities</option>
                  <option value="CRITICAL">CRITICAL</option>
                  <option value="HIGH">HIGH</option>
                </select>
              </div>
            </div>

            {filteredTriggers.length === 0 ? (
              <div style={{ padding: '36px', textAlign: 'center', color: '#6b7280', fontSize: '13px' }}>
                No early warning triggers matching selected filter criteria.
              </div>
            ) : (
              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px', textAlign: 'left' }}>
                  <thead>
                    <tr style={{ background: '#f9fafb', borderBottom: '2px solid #e5e7eb', color: '#374151' }}>
                      <th style={{ padding: '10px 12px' }}>Trigger ID</th>
                      <th style={{ padding: '10px 12px' }}>Target Site</th>
                      <th style={{ padding: '10px 12px' }}>Type</th>
                      <th style={{ padding: '10px 12px' }}>Rule Applied</th>
                      <th style={{ padding: '10px 12px' }}>Risk Score</th>
                      <th style={{ padding: '10px 12px' }}>Severity</th>
                      <th style={{ padding: '10px 12px' }}>Area (ha)</th>
                      <th style={{ padding: '10px 12px' }}>Matched Recipient</th>
                      <th style={{ padding: '10px 12px' }}>SMS Delivery</th>
                      <th style={{ padding: '10px 12px' }}>Status</th>
                      <th style={{ padding: '10px 12px' }}>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredTriggers.map((trg, idx) => {
                      const sevBadge = getSeverityBadgeColor(trg.severity);
                      return (
                        <tr key={trg.trigger_id || idx} style={{ borderBottom: '1px solid #f3f4f6' }}>
                          <td style={{ padding: '10px 12px', fontWeight: 'bold', color: '#1d4ed8' }}>
                            {trg.trigger_id}
                          </td>
                          <td style={{ padding: '10px 12px', fontWeight: '600', color: '#111827' }}>
                            {trg.target_name}
                            <div style={{ fontSize: '10px', color: '#6b7280' }}>
                              [{trg.latitude.toFixed(3)}, {trg.longitude.toFixed(3)}]
                            </div>
                          </td>
                          <td style={{ padding: '10px 12px' }}>
                            <span style={{
                              padding: '2px 6px',
                              borderRadius: '4px',
                              fontSize: '10px',
                              fontWeight: '600',
                              background: trg.target_type === 'HOTSPOT' ? '#fdf2f8' : '#f0fdf4',
                              color: trg.target_type === 'HOTSPOT' ? '#be185d' : '#15803d'
                            }}>
                              {trg.target_type}
                            </span>
                          </td>
                          <td style={{ padding: '10px 12px', color: '#374151' }}>
                            {trg.rule_name}
                          </td>
                          <td style={{ padding: '10px 12px', fontWeight: 'bold', color: trg.risk_score >= 0.8 ? '#b91c1c' : '#d97706' }}>
                            {(trg.risk_score * 100).toFixed(1)}%
                          </td>
                          <td style={{ padding: '10px 12px' }}>
                            <span style={{
                              padding: '2px 6px',
                              borderRadius: '4px',
                              fontSize: '10px',
                              fontWeight: 'bold',
                              background: sevBadge.bg,
                              color: sevBadge.text
                            }}>
                              {trg.severity}
                            </span>
                          </td>
                          <td style={{ padding: '10px 12px' }}>
                            {trg.affected_area_ha} ha
                          </td>
                          <td style={{ padding: '10px 12px' }}>
                            <strong>{trg.recipient_name || 'Mahendra Kumar'}</strong>
                            <div style={{ fontSize: '10px', color: '#6b7280' }}>Haversine Nearest</div>
                          </td>
                          <td style={{ padding: '10px 12px' }}>
                            <span style={{
                              padding: '2px 6px',
                              borderRadius: '4px',
                              fontSize: '10px',
                              fontWeight: 'bold',
                              background: '#eff6ff',
                              color: '#1d4ed8'
                            }}>
                              {trg.sms_status || 'SIMULATED'}
                            </span>
                          </td>
                          <td style={{ padding: '10px 12px' }}>
                            <span style={{
                              padding: '2px 6px',
                              borderRadius: '4px',
                              fontSize: '10px',
                              fontWeight: 'bold',
                              background: trg.status === 'ACTIVE' ? '#fee2e2' : trg.status === 'ACKNOWLEDGED' ? '#fef3c7' : '#dcfce7',
                              color: trg.status === 'ACTIVE' ? '#b91c1c' : trg.status === 'ACKNOWLEDGED' ? '#b45309' : '#15803d'
                            }}>
                              {trg.status}
                            </span>
                          </td>
                          <td style={{ padding: '10px 12px' }}>
                            {trg.status === 'ACTIVE' && (
                              <button
                                onClick={() => handleAcknowledgeTrigger(trg.trigger_id)}
                                style={{
                                  padding: '3px 8px', background: '#d97706', color: 'white',
                                  border: 'none', borderRadius: '4px', fontSize: '10px', cursor: 'pointer', fontWeight: 'bold'
                                }}
                              >
                                Ack
                              </button>
                            )}
                            {trg.status === 'ACKNOWLEDGED' && (
                              <button
                                onClick={() => handleResolveTrigger(trg.trigger_id)}
                                style={{
                                  padding: '3px 8px', background: '#16a34a', color: 'white',
                                  border: 'none', borderRadius: '4px', fontSize: '10px', cursor: 'pointer', fontWeight: 'bold'
                                }}
                              >
                                Resolve
                              </button>
                            )}
                            {trg.status === 'RESOLVED' && (
                              <span style={{ color: '#16a34a', fontSize: '11px', fontWeight: 'bold' }}>✓ Done</span>
                            )}
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}

      {/* =========================================================================
          TAB 2: GIS MAP & MULTI-TEMPORAL ALERTS (MODULE 19)
          ========================================================================= */}
      {activeTab === 'alerts' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '20px' }}>
          {/* Left Column: Interactive Leaflet Map */}
          <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', overflow: 'hidden' }}>
            <div style={{ padding: '14px', borderBottom: '1px solid #e5e7eb', background: '#f9fafb' }}>
              <div style={{ fontWeight: 'bold', fontSize: '14px', color: '#111827' }}>
                {selectedDivision === 'ALL' ? 'Karnataka Statewide Surveillance (All 4 Zones)' : `${selectedDivision} Surveillance`} ({displayedAlerts.length} Active Alert Pins)
              </div>
              <div style={{ fontSize: '12px', color: '#6b7280' }}>
                Multi-temporal ground change tracking & physical SIM Haversine routing
              </div>
            </div>

            <div style={{ height: '480px', width: '100%' }}>
              <MapContainer
                center={mapCenter}
                zoom={selectedDivision === 'ALL' ? 7 : 10}
                style={{ height: '100%', width: '100%' }}
              >
                <TileLayer
                  attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                  url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />
                <MapRecenter center={mapCenter} />

                {displayedAlerts.map(a => (
                  <Marker
                    key={a.id}
                    position={[a.latitude, a.longitude]}
                    icon={createAlertIcon(a.severity)}
                    eventHandlers={{
                      click: () => setSelectedAlert(a)
                    }}
                  >
                    <Popup>
                      <div style={{ fontSize: '12px' }}>
                        <div style={{ fontWeight: 'bold', color: '#111827' }}>{a.title}</div>
                        <div style={{ color: '#4b5563', marginTop: '2px' }}>{a.location_name}</div>
                        <div style={{ marginTop: '4px' }}>
                          <span style={{ fontWeight: 'bold' }}>Severity: </span>
                          <span style={{ color: a.severity === 'CRITICAL' ? '#b91c1c' : '#d97706' }}>{a.severity}</span>
                        </div>
                        <div style={{ marginTop: '2px' }}>
                          <span style={{ fontWeight: 'bold' }}>Status: </span>{a.status}
                        </div>
                      </div>
                    </Popup>
                  </Marker>
                ))}
              </MapContainer>
            </div>
          </div>

          {/* Right Column: Selected Alert Inspection Details */}
          <div>
            {selectedAlert ? (
              <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', padding: '20px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '14px' }}>
                  <div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      <span style={{
                        padding: '3px 8px', borderRadius: '4px', fontSize: '11px', fontWeight: 'bold',
                        background: getSeverityBadgeColor(selectedAlert.severity).bg,
                        color: getSeverityBadgeColor(selectedAlert.severity).text
                      }}>
                        {selectedAlert.severity}
                      </span>
                      <span style={{ fontSize: '12px', color: '#6b7280', fontWeight: 'bold' }}>
                        ALERT #{selectedAlert.id}
                      </span>
                    </div>
                    <h2 style={{ fontSize: '17px', fontWeight: 'bold', margin: '8px 0 2px 0', color: '#111827' }}>
                      {selectedAlert.title}
                    </h2>
                    <div style={{ fontSize: '13px', color: '#4b5563', display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <MdLocationOn size={15} style={{ color: '#ef4444' }} /> {selectedAlert.location_name}
                    </div>
                  </div>

                  {/* Lifecycle Controls */}
                  <div style={{ display: 'flex', gap: '6px' }}>
                    {selectedAlert.status === 'ACTIVE' && (
                      <button
                        onClick={() => handleAcknowledge(selectedAlert.id)}
                        style={{
                          padding: '6px 12px', background: '#d97706', color: 'white',
                          border: 'none', borderRadius: '6px', fontSize: '12px', fontWeight: 'bold', cursor: 'pointer'
                        }}
                      >
                        Acknowledge
                      </button>
                    )}
                    {selectedAlert.status === 'ACKNOWLEDGED' && (
                      <button
                        onClick={() => handleResolve(selectedAlert.id)}
                        style={{
                          padding: '6px 12px', background: '#16a34a', color: 'white',
                          border: 'none', borderRadius: '6px', fontSize: '12px', fontWeight: 'bold', cursor: 'pointer'
                        }}
                      >
                        Resolve
                      </button>
                    )}
                  </div>
                </div>

                {/* Evidence Metrics */}
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '10px', marginBottom: '16px' }}>
                  <div style={{ background: '#f8fafc', padding: '10px', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
                    <div style={{ fontSize: '11px', color: '#64748b' }}>Observation Window</div>
                    <div style={{ fontSize: '12px', fontWeight: 'bold', color: '#1e293b' }}>
                      {selectedAlert.observation_start} → {selectedAlert.observation_end}
                    </div>
                  </div>
                  <div style={{ background: '#f8fafc', padding: '10px', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
                    <div style={{ fontSize: '11px', color: '#64748b' }}>Confidence Score</div>
                    <div style={{ fontSize: '12px', fontWeight: 'bold', color: '#16a34a' }}>
                      {(selectedAlert.confidence * 100).toFixed(1)}% Verified
                    </div>
                  </div>
                  <div style={{ background: '#f8fafc', padding: '10px', borderRadius: '6px', border: '1px solid #e2e8f0' }}>
                    <div style={{ fontSize: '11px', color: '#64748b' }}>Affected Area</div>
                    <div style={{ fontSize: '12px', fontWeight: 'bold', color: '#0369a1' }}>
                      {selectedAlert.affected_area_sqkm} km²
                    </div>
                  </div>
                </div>

                {/* SMS Dispatch Simulation Preview */}
                <div style={{ marginBottom: '16px', background: '#f1f5f9', borderRadius: '6px', padding: '12px', borderLeft: '4px solid #1d4ed8' }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                    <span style={{ fontSize: '12px', fontWeight: 'bold', color: '#1e293b', display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <MdPhone size={14} /> SMS Notification Content
                    </span>
                    <span style={{ fontSize: '10px', fontWeight: 'bold', background: '#dbeafe', color: '#1e40af', padding: '2px 6px', borderRadius: '4px' }}>
                      STATUS: {selectedAlert.notification_status}
                    </span>
                  </div>
                  <pre style={{
                    margin: 0,
                    fontSize: '11px',
                    fontFamily: 'monospace',
                    whiteSpace: 'pre-wrap',
                    color: '#334155',
                    lineHeight: 1.4
                  }}>
                    {selectedAlert.message}
                  </pre>
                </div>

                {/* Recipient Routing Details */}
                {selectedAlert.recipient && (
                  <div style={{ background: '#f0fdf4', padding: '12px', borderRadius: '6px', border: '1px solid #bbf7d0', fontSize: '12px' }}>
                    <div style={{ fontWeight: 'bold', color: '#166534', marginBottom: '4px' }}>
                      Authorized Dispatch Recipient
                    </div>
                    <div style={{ color: '#15803d' }}>
                      <strong>{selectedAlert.recipient.name}</strong> ({selectedAlert.recipient.role})
                    </div>
                    <div style={{ color: '#166534', fontSize: '11px', marginTop: '2px' }}>
                      Assigned Jurisdiction: {selectedAlert.recipient.area} • Haversine Distance: <strong>{selectedAlert.recipient.distance_km?.toFixed(2)} km</strong>
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', padding: '36px', textAlign: 'center', color: '#6b7280' }}>
                Select an alert from the map to view verification evidence.
              </div>
            )}
          </div>
        </div>
      )}

      {/* =========================================================================
          TAB 3: SMS NOTIFICATIONS AUDIT LOG
          ========================================================================= */}
      {activeTab === 'notifications' && (
        <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', padding: '20px' }}>
          <h2 style={{ fontSize: '18px', fontWeight: 'bold', margin: '0 0 4px 0', color: '#111827' }}>
            SMS Notifications Delivery Audit Trail
          </h2>
          <p style={{ margin: '0 0 16px 0', color: '#6b7280', fontSize: '13px' }}>
            Full delivery logs of all real and simulated SMS dispatches sent to authorized recipients
          </p>

          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px', textAlign: 'left' }}>
              <thead>
                <tr style={{ background: '#f9fafb', borderBottom: '2px solid #e5e7eb', color: '#374151' }}>
                  <th style={{ padding: '10px 12px' }}>Notif ID</th>
                  <th style={{ padding: '10px 12px' }}>Alert ID</th>
                  <th style={{ padding: '10px 12px' }}>Recipient Name</th>
                  <th style={{ padding: '10px 12px' }}>Phone Number</th>
                  <th style={{ padding: '10px 12px' }}>Provider</th>
                  <th style={{ padding: '10px 12px' }}>Provider Msg ID</th>
                  <th style={{ padding: '10px 12px' }}>Status</th>
                  <th style={{ padding: '10px 12px' }}>Distance</th>
                  <th style={{ padding: '10px 12px' }}>Sent At</th>
                </tr>
              </thead>
              <tbody>
                {notifications.map(n => (
                  <tr key={n.id} style={{ borderBottom: '1px solid #f3f4f6' }}>
                    <td style={{ padding: '10px 12px', fontWeight: 'bold', color: '#1d4ed8' }}>#{n.id}</td>
                    <td style={{ padding: '10px 12px' }}>Alert #{n.alert_id}</td>
                    <td style={{ padding: '10px 12px', fontWeight: '600' }}>{n.recipient_name}</td>
                    <td style={{ padding: '10px 12px', fontFamily: 'monospace' }}>{n.phone_number}</td>
                    <td style={{ padding: '10px 12px' }}>{n.provider}</td>
                    <td style={{ padding: '10px 12px', fontFamily: 'monospace', fontSize: '11px', color: '#6b7280' }}>
                      {n.provider_message_id}
                    </td>
                    <td style={{ padding: '10px 12px' }}>
                      <span style={{
                        padding: '2px 6px', borderRadius: '4px', fontSize: '10px', fontWeight: 'bold',
                        background: '#eff6ff', color: '#1d4ed8'
                      }}>
                        {n.status}
                      </span>
                    </td>
                    <td style={{ padding: '10px 12px' }}>{n.distance_km ? `${n.distance_km.toFixed(2)} km` : '—'}</td>
                    <td style={{ padding: '10px 12px', color: '#6b7280' }}>
                      {new Date(n.sent_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* =========================================================================
          TAB 4: AUTHORIZED RECIPIENTS REGISTRY
          ========================================================================= */}
      {activeTab === 'recipients' && (
        <div style={{ background: '#ffffff', borderRadius: '8px', border: '1px solid #e5e7eb', padding: '20px' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '16px' }}>
            <div>
              <h2 style={{ fontSize: '18px', fontWeight: 'bold', margin: '0 0 4px 0', color: '#111827' }}>
                Authorized Alert Recipients & Mobile Directory
              </h2>
              <p style={{ margin: 0, color: '#6b7280', fontSize: '13px' }}>
                Manage verified mobile numbers to receive automated early-warning and critical land change SMS alerts via Realme USB Physical SIM
              </p>
            </div>
            <button
              onClick={() => setShowAddRecipientModal(true)}
              style={{
                padding: '9px 18px',
                background: '#059669',
                color: '#ffffff',
                border: 'none',
                borderRadius: '6px',
                fontWeight: 'bold',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                fontSize: '13px',
                boxShadow: '0 1px 2px rgba(0,0,0,0.1)'
              }}
            >
              <MdPersonAdd size={18} /> Add Mobile Number
            </button>
          </div>

          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '12px', textAlign: 'left' }}>
              <thead>
                <tr style={{ background: '#f9fafb', borderBottom: '2px solid #e5e7eb', color: '#374151' }}>
                  <th style={{ padding: '10px 12px' }}>ID</th>
                  <th style={{ padding: '10px 12px' }}>Name</th>
                  <th style={{ padding: '10px 12px' }}>Role</th>
                  <th style={{ padding: '10px 12px' }}>Mobile Number</th>
                  <th style={{ padding: '10px 12px' }}>Jurisdiction</th>
                  <th style={{ padding: '10px 12px' }}>Coordinates</th>
                  <th style={{ padding: '10px 12px' }}>Subscribed Alerts</th>
                  <th style={{ padding: '10px 12px' }}>Type</th>
                  <th style={{ padding: '10px 12px' }}>Status</th>
                  <th style={{ padding: '10px 12px', textAlign: 'center' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {recipients.map(r => (
                  <tr key={r.id} style={{ borderBottom: '1px solid #f3f4f6' }}>
                    <td style={{ padding: '10px 12px', fontWeight: 'bold', color: '#1d4ed8' }}>#{r.id}</td>
                    <td style={{ padding: '10px 12px', fontWeight: '600' }}>{r.name}</td>
                    <td style={{ padding: '10px 12px', color: '#4b5563' }}>{r.role}</td>
                    <td style={{ padding: '10px 12px', fontFamily: 'monospace', fontWeight: '600', color: '#111827' }}>
                      {r.phone_number}
                    </td>
                    <td style={{ padding: '10px 12px' }}>{r.area}</td>
                    <td style={{ padding: '10px 12px', fontSize: '11px', color: '#6b7280' }}>
                      [{r.latitude}, {r.longitude}]
                    </td>
                    <td style={{ padding: '10px 12px' }}>
                      <span style={{ fontSize: '10px', background: '#f1f5f9', padding: '2px 6px', borderRadius: '4px' }}>
                        {Array.isArray(r.alert_types) ? r.alert_types.join(', ') : r.alert_types}
                      </span>
                    </td>
                    <td style={{ padding: '10px 12px' }}>
                      <span style={{
                        padding: '2px 6px', borderRadius: '4px', fontSize: '10px', fontWeight: 'bold',
                        background: r.is_demo ? '#fef3c7' : '#e0e7ff',
                        color: r.is_demo ? '#b45309' : '#3730a3'
                      }}>
                        {r.is_demo ? 'AUTHORIZED' : 'OFFICIAL'}
                      </span>
                    </td>
                    <td style={{ padding: '10px 12px' }}>
                      <span style={{ color: r.is_active ? '#16a34a' : '#dc2626', fontWeight: 'bold' }}>
                        {r.is_active ? '✓ Active' : '✕ Disabled'}
                      </span>
                    </td>
                    <td style={{ padding: '10px 12px', textAlign: 'center' }}>
                      <div style={{ display: 'flex', gap: '6px', justifyContent: 'center' }}>
                        <button
                          onClick={() => handleSendTestToRecipient(r.id, r.name, r.phone_number)}
                          disabled={sendingTestRecId === r.id}
                          title="Send instant test alert SMS to this number via Realme USB Physical SIM"
                          style={{
                            padding: '4px 10px',
                            background: sendingTestRecId === r.id ? '#9ca3af' : '#2563eb',
                            color: '#ffffff',
                            border: 'none',
                            borderRadius: '4px',
                            fontSize: '11px',
                            fontWeight: '600',
                            cursor: sendingTestRecId === r.id ? 'not-allowed' : 'pointer',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '4px'
                          }}
                        >
                          <MdSend size={12} /> {sendingTestRecId === r.id ? 'Sending...' : 'Test SMS'}
                        </button>
                        <button
                          onClick={() => handleDeleteRecipient(r.id, r.name)}
                          title="Remove recipient"
                          style={{
                            padding: '4px 8px',
                            background: '#fee2e2',
                            color: '#b91c1c',
                            border: '1px solid #fca5a5',
                            borderRadius: '4px',
                            fontSize: '11px',
                            cursor: 'pointer'
                          }}
                        >
                          <MdDelete size={14} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* =========================================================================
          MODAL 1: EARLY WARNING SCENARIO SIMULATION MODAL (PHASE 14)
          ========================================================================= */}
      {showSimModal && (
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
          backgroundColor: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{
            background: 'white', borderRadius: '8px', padding: '24px', width: '560px',
            maxWidth: '90%', maxHeight: '90vh', overflowY: 'auto'
          }}>
            <h2 style={{ margin: '0 0 6px 0', fontSize: '18px', fontWeight: 'bold', color: '#111827' }}>
              Simulate Early Warning Scenario & SMS Trigger
            </h2>
            <p style={{ margin: '0 0 16px 0', fontSize: '13px', color: '#6b7280' }}>
              Test multi-temporal rule thresholds against hypothetical transformation stress vectors with immediate SMS dispatch feedback.
            </p>

            <form onSubmit={handleSimulateTrigger}>
              <div style={{ marginBottom: '12px' }}>
                <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>
                  Target Growth Corridor / Site
                </label>
                <input
                  type="text"
                  value={simLocationName}
                  onChange={(e) => setSimLocationName(e.target.value)}
                  style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '12px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>
                    Simulated Risk Score (0.0 – 1.0)
                  </label>
                  <input
                    type="number"
                    step="0.01"
                    min="0.0"
                    max="1.0"
                    value={simRisk}
                    onChange={(e) => setSimRisk(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                  />
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>
                    Evaluate Against Rule
                  </label>
                  <select
                    value={simRuleId}
                    onChange={(e) => setSimRuleId(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px' }}
                  >
                    <option value="RULE-01-WETLAND">RULE-01 (Wetland Encroachment)</option>
                    <option value="RULE-02-HOTSPOT-FRONTIER">RULE-02 (Hotspot Frontier)</option>
                    <option value="RULE-03-VEGETATION-LOSS">RULE-03 (Vegetation Degradation)</option>
                    <option value="RULE-04-AGRICULTURE-CONVERSION">RULE-04 (Agricultural Conversion)</option>
                    <option value="RULE-05-HIGH-RISK-SURGE">RULE-05 (High Risk Surge)</option>
                  </select>
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '16px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>Current Land Class</label>
                  <select
                    value={simClass}
                    onChange={(e) => setSimClass(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px' }}
                  >
                    <option value="Cropland">Cropland</option>
                    <option value="Water">Water</option>
                    <option value="Tree/Forest">Tree/Forest</option>
                    <option value="Grassland">Grassland</option>
                  </select>
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>Transition Target</label>
                  <select
                    value={simTargetClass}
                    onChange={(e) => setSimTargetClass(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px' }}
                  >
                    <option value="Built-up">Built-up</option>
                    <option value="Bare/Sparse land">Bare/Sparse land</option>
                  </select>
                </div>
              </div>

              {/* Simulation Result Preview */}
              {simResult && (
                <div style={{ background: '#f0fdf4', padding: '12px', borderRadius: '6px', border: '1px solid #bbf7d0', fontSize: '12px', marginBottom: '16px' }}>
                  <div style={{ fontWeight: 'bold', color: '#166534', marginBottom: '4px' }}>
                    ✓ Simulation Success: {simResult.rule_name}
                  </div>
                  <div style={{ color: '#15803d' }}>
                    Trigger ID: <strong>{simResult.trigger?.trigger_id}</strong> | Matched: <strong>{simResult.trigger?.recipient_name}</strong>
                  </div>
                  <div style={{ color: '#166534', fontSize: '11px', marginTop: '2px' }}>
                    SMS Status: <strong>{simResult.trigger?.sms_status}</strong> | Alert Created: <strong>{simResult.alert_created ? 'Yes' : 'No'}</strong>
                  </div>
                </div>
              )}

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
                <button
                  type="button"
                  onClick={() => setShowSimModal(false)}
                  style={{ padding: '8px 16px', background: '#f3f4f6', border: '1px solid #d1d5db', borderRadius: '6px', fontWeight: '600', cursor: 'pointer' }}
                >
                  Close
                </button>
                <button
                  type="submit"
                  disabled={isSimulating}
                  style={{ padding: '8px 18px', background: '#4f46e5', color: 'white', border: 'none', borderRadius: '6px', fontWeight: 'bold', cursor: 'pointer' }}
                >
                  {isSimulating ? 'Evaluating...' : 'Simulate & Dispatch'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* =========================================================================
          MODAL 2: DIRECT MODULE 19 TEST ALERT MODAL
          ========================================================================= */}
      {showTestModal && (
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
          backgroundColor: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{
            background: 'white', borderRadius: '8px', padding: '24px', width: '500px',
            maxWidth: '90%', maxHeight: '90vh', overflowY: 'auto'
          }}>
            <h2 style={{ margin: '0 0 6px 0', fontSize: '18px', fontWeight: 'bold', color: '#111827' }}>
              Generate Test Multi-Temporal Alert (Module 19)
            </h2>
            <p style={{ margin: '0 0 16px 0', fontSize: '13px', color: '#6b7280' }}>
              Creates a multi-temporal alert and dispatches a simulated SMS notification to authorized recipient Mahendra Kumar.
            </p>

            <form onSubmit={handleTriggerTestAlert}>
              <div style={{ marginBottom: '12px' }}>
                <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>Alert Type</label>
                <select
                  value={testType}
                  onChange={(e) => setTestType(e.target.value)}
                  style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px' }}
                >
                  <option value="WATER_BODY_REDUCTION">WATER_BODY_REDUCTION (e.g. Lake / Wetland shrinking)</option>
                  <option value="VEGETATION_LOSS">VEGETATION_LOSS (Forest / Tree canopy loss)</option>
                  <option value="AGRICULTURE_CONVERSION">AGRICULTURE_CONVERSION (Cropland to Built-up)</option>
                  <option value="URBAN_EXPANSION">URBAN_EXPANSION (Rapid Urbanization)</option>
                  <option value="HIGH_TRANSFORMATION_RISK">HIGH_TRANSFORMATION_RISK (AI Model Risk Projection)</option>
                </select>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '12px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>Severity</label>
                  <select
                    value={testSeverity}
                    onChange={(e) => setTestSeverity(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px' }}
                  >
                    <option value="CRITICAL">CRITICAL</option>
                    <option value="HIGH">HIGH</option>
                    <option value="MEDIUM">MEDIUM</option>
                    <option value="LOW">LOW</option>
                  </select>
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>Affected Area (km²)</label>
                  <input
                    type="number"
                    step="0.05"
                    value={testArea}
                    onChange={(e) => setTestArea(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                  />
                </div>
              </div>

              <div style={{ marginBottom: '12px' }}>
                <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>Location Name</label>
                <input
                  type="text"
                  value={testLocationName}
                  onChange={(e) => setTestLocationName(e.target.value)}
                  style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '20px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>Latitude</label>
                  <input
                    type="number"
                    step="0.0001"
                    value={testLat}
                    onChange={(e) => setTestLat(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                  />
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>Longitude</label>
                  <input
                    type="number"
                    step="0.0001"
                    value={testLon}
                    onChange={(e) => setTestLon(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                  />
                </div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
                <button
                  type="button"
                  onClick={() => setShowTestModal(false)}
                  style={{ padding: '8px 16px', background: '#f3f4f6', border: '1px solid #d1d5db', borderRadius: '6px', fontWeight: '600', cursor: 'pointer' }}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmittingTest}
                  style={{ padding: '8px 18px', background: '#1d4ed8', color: 'white', border: 'none', borderRadius: '6px', fontWeight: 'bold', cursor: 'pointer' }}
                >
                  {isSubmittingTest ? 'Generating...' : 'Dispatch Alert & SMS'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* =========================================================================
          MODAL 3: ADD AUTHORIZED RECIPIENT & MOBILE NUMBER MODAL
          ========================================================================= */}
      {showAddRecipientModal && (
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
          backgroundColor: 'rgba(0,0,0,0.5)', display: 'flex', alignItems: 'center', justifyContent: 'center',
          zIndex: 1000
        }}>
          <div style={{
            background: 'white', borderRadius: '8px', padding: '24px', width: '540px',
            maxWidth: '90%', maxHeight: '90vh', overflowY: 'auto'
          }}>
            <h2 style={{ margin: '0 0 6px 0', fontSize: '18px', fontWeight: 'bold', color: '#111827', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <MdPersonAdd style={{ color: '#059669' }} /> Add Alert Recipient & Mobile Number
            </h2>
            <p style={{ margin: '0 0 16px 0', fontSize: '13px', color: '#6b7280' }}>
              Register a mobile phone number to receive automated SMS alerts dispatched directly via the connected Realme 11x 5G physical SIM.
            </p>

            <form onSubmit={handleAddRecipient}>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '12px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>
                    Full Name <span style={{ color: '#dc2626' }}>*</span>
                  </label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. Mahendra Kumar"
                    value={newRecName}
                    onChange={(e) => setNewRecName(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                  />
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>
                    Mobile Phone Number <span style={{ color: '#dc2626' }}>*</span>
                  </label>
                  <input
                    type="tel"
                    required
                    placeholder="e.g. 9392068514"
                    value={newRecPhone}
                    onChange={(e) => setNewRecPhone(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '12px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>
                    Organizational Role
                  </label>
                  <input
                    type="text"
                    placeholder="e.g. Field Officer / Inspector"
                    value={newRecRole}
                    onChange={(e) => setNewRecRole(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                  />
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>
                    Assigned Jurisdiction / Area
                  </label>
                  <input
                    type="text"
                    placeholder="e.g. Bengaluru Urban"
                    value={newRecArea}
                    onChange={(e) => setNewRecArea(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                  />
                </div>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px', marginBottom: '16px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>
                    Base Latitude
                  </label>
                  <input
                    type="number"
                    step="0.0001"
                    value={newRecLat}
                    onChange={(e) => setNewRecLat(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                  />
                </div>
                <div>
                  <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '4px' }}>
                    Base Longitude
                  </label>
                  <input
                    type="number"
                    step="0.0001"
                    value={newRecLon}
                    onChange={(e) => setNewRecLon(e.target.value)}
                    style={{ width: '100%', padding: '8px', borderRadius: '6px', border: '1px solid #d1d5db', fontSize: '13px', boxSizing: 'border-box' }}
                  />
                </div>
              </div>

              <div style={{ marginBottom: '18px' }}>
                <label style={{ display: 'block', fontSize: '13px', fontWeight: '600', marginBottom: '6px' }}>
                  Subscribed Alert Types:
                </label>
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', fontSize: '12px' }}>
                  {[
                    { key: 'WATER_BODY_REDUCTION', label: '💧 Water-Body Reduction' },
                    { key: 'VEGETATION_LOSS', label: '🌲 Vegetation / Forest Loss' },
                    { key: 'URBAN_EXPANSION', label: '🏙️ Urban / Built-up Expansion' },
                    { key: 'AGRICULTURE_CONVERSION', label: '🌾 Agricultural Conversion' },
                    { key: 'HIGH_TRANSFORMATION_RISK', label: '⚠️ High Risk Early Warning' }
                  ].map(item => (
                    <label key={item.key} style={{ display: 'flex', alignItems: 'center', gap: '6px', cursor: 'pointer' }}>
                      <input
                        type="checkbox"
                        checked={newRecAlertTypes.includes(item.key)}
                        onChange={() => toggleAlertType(item.key)}
                      />
                      {item.label}
                    </label>
                  ))}
                </div>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
                <button
                  type="button"
                  onClick={() => setShowAddRecipientModal(false)}
                  style={{ padding: '8px 16px', background: '#f3f4f6', border: '1px solid #d1d5db', borderRadius: '6px', fontWeight: '600', cursor: 'pointer' }}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmittingRecipient}
                  style={{
                    padding: '8px 20px',
                    background: '#059669',
                    color: 'white',
                    border: 'none',
                    borderRadius: '6px',
                    fontWeight: 'bold',
                    cursor: 'pointer',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '6px'
                  }}
                >
                  <MdCheckCircle size={16} />
                  {isSubmittingRecipient ? 'Registering...' : 'Save Recipient'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default Alerts;
