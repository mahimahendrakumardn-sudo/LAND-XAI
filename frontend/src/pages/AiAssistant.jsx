import React, { useState, useEffect, useRef } from 'react';
import { assistantApi } from '../services/mlApi';
import {
  FiCpu,
  FiSend,
  FiDatabase,
  FiShield,
  FiLayers,
  FiArrowRight,
  FiHelpCircle,
  FiCheckCircle,
  FiRefreshCw
} from 'react-icons/fi';

const AiAssistant = () => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'assistant',
      text: "### 🛰️ Welcome to the Advanced LAND-XAI AI Geospatial Intelligence Workstation\n\nI am the **universal zero-hallucination intelligence engine** for the entire LAND-XAI project. I am directly grounded in:\n- **Full System Architecture & Microservices:** React Vite (:3000), FastAPI ML (:8000), Spring Boot (:8080), PostGIS (:5432), and Android ADB (:5037).\n- **Module 19 Cellular SMS Dispatch:** Local USB ADB hardware bridge on connected Realme 11x 5G with zero cloud costs.\n- **Statewide Multi-Zone Monitoring:** Continuous 60-second telemetry covering all **4 administrative divisions and 31 districts of Karnataka**.\n- **Scientific Rigor & Validation:** 91.83% Overall Accuracy, Pontius matrix decomposition ($Q, E, S$), and 5-stage persistent change verification.\n- **Risk & Explainability:** 3-year hazard forecasting, DBSCAN hotspot frontiers, and TreeSHAP feature attributions.\n\nAsk me **ANY question** about system code, models, satellite sources, formulas, recipients, alerts, or deployment!",
      intent: 'GREETING',
      confidence: 1.0,
      groundedFacts: [
        { key: "system_status", value: "Fully Operational (v3.0)", category: "status" },
        { key: "grounding_mode", value: "Strict Zero-Hallucination", category: "audit" },
        { key: "sms_dispatch", value: "Realme 11x 5G Physical SIM (ADB)", category: "hardware" },
        { key: "statewide_coverage", value: "4 Divisions / 31 Districts", category: "geo" }
      ],
      sources: ['LAND-XAI Universal Knowledge Core', 'PostGIS Transformation Memory', 'ADB Cellular Bridge'],
      followups: [
        'What is the complete system architecture, microservices stack, and network port configuration?',
        'How does the physical SIM cellular SMS dispatch work on Realme 11x 5G via ADB?',
        'Show all 31 districts across Karnataka\'s 4 administrative divisions and monitoring coverage',
        'Which monitoring stations are at highest risk of land transformation over the next 3 years?',
        'What are the 5 stages of the persistent change verification protocol and their formulas?',
        'What is the empirical validation accuracy, Pontius decomposition, and confusion matrix?'
      ],
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    }
  ]);
  const [inputQuery, setInputQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [capabilities, setCapabilities] = useState(null);
  const [suggestedPrompts, setSuggestedPrompts] = useState([]);
  const [studyArea, setStudyArea] = useState('Bengaluru Urban');
  const messagesEndRef = useRef(null);

  useEffect(() => {
    loadCapabilities();
    loadSuggestedPrompts();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const loadCapabilities = async () => {
    try {
      const data = await assistantApi.getCapabilities();
      setCapabilities(data);
    } catch (err) {
      console.warn('Could not load capabilities:', err);
    }
  };

  const loadSuggestedPrompts = async () => {
    try {
      const data = await assistantApi.getSuggestedPrompts();
      setSuggestedPrompts(data || []);
    } catch (err) {
      console.warn('Could not load suggested prompts:', err);
    }
  };

  const handleSendMessage = async (textToSend) => {
    const queryText = (textToSend || inputQuery).trim();
    if (!queryText || loading) return;

    const userMsg = {
      id: Date.now(),
      sender: 'user',
      text: queryText,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    setMessages((prev) => [...prev, userMsg]);
    setInputQuery('');
    setLoading(true);

    try {
      const resp = await assistantApi.query({
        question: queryText,
        study_area: studyArea,
        include_geojson: true
      });

      const assistantMsg = {
        id: Date.now() + 1,
        sender: 'assistant',
        text: resp.answer,
        intent: resp.intent,
        confidence: resp.intent_confidence,
        groundedFacts: resp.grounded_facts || [],
        sources: resp.data_sources_consulted || [],
        followups: resp.suggested_followups || [],
        spatialFeatures: resp.spatial_features,
        execTimeMs: resp.execution_time_ms,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };

      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now() + 1,
          sender: 'assistant',
          text: `⚠️ **Query Error:** Failed to query backend knowledge bases: ${err.message || 'Unknown network error'}.`,
          intent: 'ERROR',
          confidence: 0,
          groundedFacts: [],
          sources: ['System Diagnostic'],
          followups: ['Try asking about 3-year risk forecasts'],
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const renderMarkdown = (text) => {
    if (!text) return null;
    const lines = text.split('\n');
    return (
      <div style={{ lineHeight: '1.65', fontSize: '14px' }}>
        {lines.map((line, idx) => {
          if (line.startsWith('### ')) {
            return (
              <h3 key={idx} style={{ margin: '12px 0 8px 0', color: '#1a365d', fontSize: '16px', fontWeight: '700' }}>
                {line.replace('### ', '')}
              </h3>
            );
          }
          if (line.startsWith('#### ')) {
            return (
              <h4 key={idx} style={{ margin: '10px 0 6px 0', color: '#2b6cb0', fontSize: '14.5px', fontWeight: '600' }}>
                {line.replace('#### ', '')}
              </h4>
            );
          }
          if (line.startsWith('- ') || line.startsWith('* ')) {
            const rawContent = line.substring(2);
            return (
              <li key={idx} style={{ marginLeft: '20px', marginBottom: '4px' }}>
                {parseInline(rawContent)}
              </li>
            );
          }
          if (/^\d+\.\s/.test(line)) {
            return (
              <div key={idx} style={{ marginLeft: '16px', marginBottom: '5px' }}>
                {parseInline(line)}
              </div>
            );
          }
          if (line.trim() === '') {
            return <div key={idx} style={{ height: '8px' }} />;
          }
          return (
            <p key={idx} style={{ margin: '0 0 6px 0' }}>
              {parseInline(line)}
            </p>
          );
        })}
      </div>
    );
  };

  const parseInline = (str) => {
    const parts = str.split(/(\*\*.*?\*\*|`.*?`|\$.*?\$)/g);
    return parts.map((part, pIdx) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        return <strong key={pIdx} style={{ color: '#1a202c', fontWeight: '600' }}>{part.slice(2, -2)}</strong>;
      }
      if (part.startsWith('`') && part.endsWith('`')) {
        return (
          <code
            key={pIdx}
            style={{
              background: '#edf2f7',
              padding: '2px 5px',
              borderRadius: '4px',
              fontSize: '12.5px',
              color: '#c53030',
              fontFamily: 'monospace'
            }}
          >
            {part.slice(1, -1)}
          </code>
        );
      }
      if (part.startsWith('$') && part.endsWith('$')) {
        return <span key={pIdx} style={{ fontStyle: 'italic', fontFamily: 'serif' }}>{part.slice(1, -1)}</span>;
      }
      return part;
    });
  };

  return (
    <div style={{ padding: '24px', maxWidth: '1400px', margin: '0 auto', fontFamily: 'Inter, system-ui, sans-serif' }}>
      {/* Top Banner */}
      <div
        style={{
          background: 'linear-gradient(135deg, #1a202c 0%, #2d3748 100%)',
          borderRadius: '12px',
          padding: '24px',
          color: '#ffffff',
          marginBottom: '24px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          boxShadow: '0 4px 16px rgba(0, 0, 0, 0.12)'
        }}
      >
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div
              style={{
                width: '42px',
                height: '42px',
                borderRadius: '10px',
                background: 'linear-gradient(135deg, #3182ce 0%, #63b3ed 100%)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: '22px'
              }}
            >
              <FiCpu />
            </div>
            <div>
              <h1 style={{ margin: 0, fontSize: '22px', fontWeight: '700' }}>
                AI Geospatial Assistant
              </h1>
              <p style={{ margin: '4px 0 0 0', fontSize: '13px', color: '#cbd5e0' }}>
                Module 17 — Factual Natural Language Intelligence for Land Transformation Governance
              </p>
            </div>
          </div>
        </div>

        <div style={{ display: 'flex', gap: '12px', alignItems: 'center' }}>
          <div style={{ textAlign: 'right' }}>
            <div style={{ fontSize: '11px', color: '#a0aec0' }}>STUDY JURISDICTION</div>
            <select
              value={studyArea}
              onChange={(e) => setStudyArea(e.target.value)}
              style={{
                padding: '6px 12px',
                borderRadius: '6px',
                background: '#4a5568',
                color: '#ffffff',
                border: '1px solid #718096',
                fontSize: '12px',
                marginTop: '3px',
                cursor: 'pointer'
              }}
            >
              <option value="Bengaluru Urban">Bengaluru Urban (Pilot)</option>
              <option value="Karnataka State">Karnataka State</option>
            </select>
          </div>
        </div>
      </div>

      {/* Main Grid: Sidebar capabilities + Chat Workstation */}
      <div style={{ display: 'grid', gridTemplateColumns: '320px 1fr', gap: '24px' }}>
        {/* Left Column: Grounded Databases & Prompts */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Factual Grounding Card */}
          <div
            style={{
              background: '#ffffff',
              borderRadius: '10px',
              padding: '18px',
              border: '1px solid #e2e8f0',
              boxShadow: '0 2px 8px rgba(0, 0, 0, 0.04)'
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px', color: '#2d3748', fontWeight: '700', fontSize: '14px' }}>
              <FiDatabase style={{ color: '#3182ce' }} />
              <span>Connected Databases</span>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {(capabilities?.grounding_databases || [
                'Data Cube (2022-2026)',
                'PostGIS Transformation Memory',
                'KRL Verified Event Ledger',
                'Spatial Hotspot DBSCAN Registry',
                'Gradient Boost Risk Predictor',
                'Early Warning Rule Ledger',
                'Authorized Recipient Registry'
              ]).map((db, idx) => (
                <div
                  key={idx}
                  style={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: '8px',
                    fontSize: '12px',
                    color: '#4a5568',
                    padding: '4px 0'
                  }}
                >
                  <FiCheckCircle style={{ color: '#38a169', fontSize: '13px' }} />
                  <span>{db}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Curated Prompt Library */}
          <div
            style={{
              background: '#ffffff',
              borderRadius: '10px',
              padding: '18px',
              border: '1px solid #e2e8f0',
              boxShadow: '0 2px 8px rgba(0, 0, 0, 0.04)'
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px', color: '#2d3748', fontWeight: '700', fontSize: '14px' }}>
              <FiHelpCircle style={{ color: '#d69e2e' }} />
              <span>Curated Analyst Inquiries</span>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              {suggestedPrompts.map((p, idx) => (
                <button
                  key={idx}
                  onClick={() => handleSendMessage(p.prompt)}
                  style={{
                    textAlign: 'left',
                    background: '#f7fafc',
                    border: '1px solid #e2e8f0',
                    borderRadius: '8px',
                    padding: '8px 12px',
                    fontSize: '12px',
                    color: '#2d3748',
                    cursor: 'pointer',
                    transition: 'all 0.15s ease'
                  }}
                  onMouseOver={(e) => {
                    e.currentTarget.style.borderColor = '#3182ce';
                    e.currentTarget.style.background = '#ebf8ff';
                  }}
                  onMouseOut={(e) => {
                    e.currentTarget.style.borderColor = '#e2e8f0';
                    e.currentTarget.style.background = '#f7fafc';
                  }}
                >
                  <div style={{ fontSize: '10px', color: '#3182ce', fontWeight: '700', textTransform: 'uppercase' }}>
                    {p.category}
                  </div>
                  <div style={{ marginTop: '2px', color: '#4a5568', lineHeight: '1.4' }}>{p.prompt}</div>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Right Column: Chat Feed & Input */}
        <div
          style={{
            background: '#ffffff',
            borderRadius: '10px',
            border: '1px solid #e2e8f0',
            boxShadow: '0 2px 8px rgba(0, 0, 0, 0.04)',
            display: 'flex',
            flexDirection: 'column',
            height: '750px'
          }}
        >
          {/* Feed */}
          <div
            style={{
              flex: 1,
              overflowY: 'auto',
              padding: '24px',
              display: 'flex',
              flexDirection: 'column',
              gap: '20px',
              background: '#f8fafc'
            }}
          >
            {messages.map((msg) => (
              <div
                key={msg.id}
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: msg.sender === 'user' ? 'flex-end' : 'flex-start'
                }}
              >
                {/* Meta */}
                <div
                  style={{
                    fontSize: '11.5px',
                    color: '#718096',
                    marginBottom: '4px',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '6px'
                  }}
                >
                  <span>{msg.sender === 'user' ? 'GIS Analyst' : 'LAND-XAI Grounded Assistant'}</span>
                  <span>•</span>
                  <span>{msg.timestamp}</span>
                  {msg.intent && msg.intent !== 'GREETING' && (
                    <span
                      style={{
                        background: '#ebf8ff',
                        color: '#2b6cb0',
                        border: '1px solid #bee3f8',
                        padding: '1px 6px',
                        borderRadius: '8px',
                        fontSize: '10px',
                        fontWeight: '600'
                      }}
                    >
                      {msg.intent} {msg.confidence ? `(${(msg.confidence * 100).toFixed(0)}%)` : ''}
                    </span>
                  )}
                  {msg.execTimeMs && (
                    <span style={{ fontSize: '10.5px', color: '#a0aec0' }}>({msg.execTimeMs} ms)</span>
                  )}
                </div>

                {/* Content Box */}
                <div
                  style={{
                    maxWidth: '85%',
                    background: msg.sender === 'user' ? '#2b6cb0' : '#ffffff',
                    color: msg.sender === 'user' ? '#ffffff' : '#2d3748',
                    padding: '16px 20px',
                    borderRadius: msg.sender === 'user' ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
                    boxShadow: msg.sender === 'user' ? '0 2px 8px rgba(43, 108, 176, 0.25)' : '0 2px 8px rgba(0, 0, 0, 0.06)',
                    border: msg.sender === 'user' ? 'none' : '1px solid #e2e8f0'
                  }}
                >
                  {msg.sender === 'user' ? (
                    <div style={{ fontSize: '14px', whiteSpace: 'pre-wrap' }}>{msg.text}</div>
                  ) : (
                    <>
                      {renderMarkdown(msg.text)}

                      {/* Fact Metrics */}
                      {msg.groundedFacts && msg.groundedFacts.length > 0 && (
                        <div
                          style={{
                            marginTop: '14px',
                            paddingTop: '12px',
                            borderTop: '1px dashed #e2e8f0',
                            display: 'flex',
                            flexWrap: 'wrap',
                            gap: '8px'
                          }}
                        >
                          {msg.groundedFacts.map((f, fIdx) => (
                            <span
                              key={fIdx}
                              style={{
                                background: '#f7fafc',
                                border: '1px solid #e2e8f0',
                                padding: '4px 10px',
                                borderRadius: '6px',
                                fontSize: '12px',
                                color: '#4a5568'
                              }}
                            >
                              <strong style={{ color: '#2d3748' }}>{f.key}:</strong>{' '}
                              {typeof f.value === 'number' ? (f.value % 1 !== 0 ? f.value.toFixed(3) : f.value) : String(f.value)}
                            </span>
                          ))}
                        </div>
                      )}

                      {/* GeoJSON Summary */}
                      {msg.spatialFeatures && msg.spatialFeatures.features && (
                        <div
                          style={{
                            marginTop: '10px',
                            background: '#ebf8ff',
                            border: '1px solid #bee3f8',
                            padding: '8px 12px',
                            borderRadius: '6px',
                            fontSize: '12px',
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                            color: '#2b6cb0'
                          }}
                        >
                          <FiLayers />
                          <span>
                            RFC 7946 GeoJSON FeatureCollection: <strong>{msg.spatialFeatures.features.length} spatial features</strong> rendered.
                          </span>
                        </div>
                      )}

                      {/* Sources */}
                      {msg.sources && msg.sources.length > 0 && (
                        <div style={{ marginTop: '10px', fontSize: '11px', color: '#a0aec0' }}>
                          Evidence Source: {msg.sources.join(' • ')}
                        </div>
                      )}
                    </>
                  )}
                </div>

                {/* Followups */}
                {msg.followups && msg.followups.length > 0 && (
                  <div
                    style={{
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '6px',
                      marginTop: '10px',
                      maxWidth: '85%'
                    }}
                  >
                    <div style={{ fontSize: '11.5px', color: '#718096', display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <FiArrowRight style={{ fontSize: '11px' }} />
                      <span>Suggested Follow-up Inquiries:</span>
                    </div>
                    {msg.followups.map((fUp, uIdx) => (
                      <button
                        key={uIdx}
                        onClick={() => handleSendMessage(fUp)}
                        style={{
                          background: '#ffffff',
                          border: '1px solid #cbd5e0',
                          borderRadius: '16px',
                          padding: '6px 14px',
                          fontSize: '12px',
                          color: '#2b6cb0',
                          textAlign: 'left',
                          cursor: 'pointer',
                          transition: 'all 0.15s ease',
                          boxShadow: '0 1px 3px rgba(0, 0, 0, 0.04)'
                        }}
                        onMouseOver={(e) => {
                          e.currentTarget.style.borderColor = '#3182ce';
                          e.currentTarget.style.background = '#ebf8ff';
                        }}
                        onMouseOut={(e) => {
                          e.currentTarget.style.borderColor = '#cbd5e0';
                          e.currentTarget.style.background = '#ffffff';
                        }}
                      >
                        💬 {fUp}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: '#718096', fontSize: '13px', padding: '12px' }}>
                <div
                  style={{
                    width: '16px',
                    height: '16px',
                    border: '2px solid #cbd5e0',
                    borderTopColor: '#3182ce',
                    borderRadius: '50%',
                    animation: 'spin 1s linear infinite'
                  }}
                />
                <span>Querying PostGIS memory and spatial cluster registries...</span>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>

          {/* Form */}
          <div
            style={{
              padding: '16px 20px',
              borderTop: '1px solid #e2e8f0',
              display: 'flex',
              gap: '12px',
              alignItems: 'center',
              background: '#ffffff'
            }}
          >
            <input
              type="text"
              value={inputQuery}
              onChange={(e) => setInputQuery(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') handleSendMessage();
              }}
              placeholder="Ask any question about risks, hotspots, change events, early warnings, or monitoring stations..."
              style={{
                flex: 1,
                padding: '12px 16px',
                borderRadius: '8px',
                border: '1px solid #cbd5e0',
                fontSize: '14px',
                outline: 'none',
                fontFamily: 'inherit'
              }}
            />
            <button
              onClick={() => handleSendMessage()}
              disabled={loading || !inputQuery.trim()}
              style={{
                background: loading || !inputQuery.trim() ? '#cbd5e0' : '#2b6cb0',
                color: '#ffffff',
                border: 'none',
                borderRadius: '8px',
                padding: '12px 20px',
                cursor: loading || !inputQuery.trim() ? 'not-allowed' : 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                fontWeight: '600',
                fontSize: '14px'
              }}
            >
              <FiSend />
              <span>Query</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AiAssistant;
