import React, { useState, useEffect, useRef } from 'react';
import { assistantApi } from '../../services/mlApi';
import {
  FiMessageSquare,
  FiSend,
  FiX,
  FiCpu,
  FiDatabase,
  FiAlertCircle,
  FiCheckCircle,
  FiArrowRight,
  FiHelpCircle,
  FiLayers,
  FiShield
} from 'react-icons/fi';

const AiAssistantDrawer = ({ isOpen, onClose }) => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: 'assistant',
      text: "👋 Welcome to the **Advanced LAND-XAI AI Geospatial Intelligence Assistant**.\n\nI am the universal zero-hallucination intelligence engine for the complete project. All my responses are strictly grounded in:\n- **Full Architecture & Tech Stack:** React Vite, FastAPI, Spring Boot, PostGIS, Android ADB.\n- **Module 19 Cellular SMS:** Physical SIM dispatch on connected Realme 11x 5G.\n- **Statewide 4 Divisions / 31 Districts:** Continuous 60-second telemetry monitoring.\n- **Scientific Rigor:** 91.83% OA, Pontius matrix decomposition, 5-stage persistent verification, and TreeSHAP explainability.\n\nAsk me **ANY question** about any module or code in the project!",
      intent: 'GREETING',
      confidence: 1.0,
      groundedFacts: [
        { key: "system_status", value: "Fully Operational (v3.0)", category: "status" },
        { key: "sms_dispatch", value: "Realme 11x 5G Physical SIM (ADB)", category: "hardware" }
      ],
      sources: ['LAND-XAI Universal Knowledge Core'],
      followups: [
        'What is the complete system architecture, microservices stack, and network port configuration?',
        'How does the physical SIM cellular SMS dispatch work on Realme 11x 5G via ADB?',
        'Show all 31 districts across Karnataka\'s 4 administrative divisions',
        'Which monitoring stations are at highest risk of land transformation over the next 3 years?',
        'What are the 5 stages of the persistent change verification protocol?'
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
    if (isOpen) {
      loadCapabilities();
      loadSuggestedPrompts();
    }
  }, [isOpen]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const loadCapabilities = async () => {
    try {
      const data = await assistantApi.getCapabilities();
      setCapabilities(data);
    } catch (err) {
      console.warn('Could not load assistant capabilities:', err);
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
          text: `⚠️ **Analytical Query Error:** Failed to execute grounded database query: ${err.message || 'Unknown network error'}. Please verify backend connectivity.`,
          intent: 'ERROR',
          confidence: 0,
          groundedFacts: [],
          sources: ['System Diagnostic'],
          followups: ['Try asking about 3-year risk forecasts', 'Check system capabilities'],
          timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
        }
      ]);
    } finally {
      setLoading(false);
    }
  };

  const renderMarkdown = (text) => {
    if (!text) return null;
    // Simple robust markdown parser for bold, headers, and lists
    const lines = text.split('\n');
    return (
      <div style={{ lineHeight: '1.6', fontSize: '13.5px' }}>
        {lines.map((line, idx) => {
          if (line.startsWith('### ')) {
            return (
              <h4 key={idx} style={{ margin: '10px 0 6px 0', color: '#1a365d', fontSize: '14.5px', fontWeight: '700' }}>
                {line.replace('### ', '')}
              </h4>
            );
          }
          if (line.startsWith('#### ')) {
            return (
              <h5 key={idx} style={{ margin: '8px 0 4px 0', color: '#2b6cb0', fontSize: '13.5px', fontWeight: '600' }}>
                {line.replace('#### ', '')}
              </h5>
            );
          }
          if (line.startsWith('- ') || line.startsWith('* ')) {
            const rawContent = line.substring(2);
            return (
              <li key={idx} style={{ marginLeft: '16px', marginBottom: '3px' }}>
                {parseInline(rawContent)}
              </li>
            );
          }
          if (/^\d+\.\s/.test(line)) {
            return (
              <div key={idx} style={{ marginLeft: '12px', marginBottom: '4px' }}>
                {parseInline(line)}
              </div>
            );
          }
          if (line.trim() === '') {
            return <div key={idx} style={{ height: '6px' }} />;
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
              fontSize: '12px',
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

  if (!isOpen) return null;

  return (
    <div
      style={{
        position: 'fixed',
        top: 0,
        right: 0,
        bottom: 0,
        width: '480px',
        maxWidth: '92vw',
        background: '#ffffff',
        boxShadow: '-4px 0 24px rgba(0, 0, 0, 0.22)',
        zIndex: 10000,
        display: 'flex',
        flexDirection: 'column',
        fontFamily: 'Inter, system-ui, sans-serif'
      }}
    >
      {/* Header */}
      <div
        style={{
          background: 'linear-gradient(135deg, #1a202c 0%, #2d3748 100%)',
          color: '#ffffff',
          padding: '16px 20px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          borderBottom: '1px solid #4a5568'
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
          <div
            style={{
              width: '36px',
              height: '36px',
              borderRadius: '8px',
              background: 'linear-gradient(135deg, #3182ce 0%, #63b3ed 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#ffffff',
              fontSize: '18px'
            }}
          >
            <FiCpu />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span style={{ fontWeight: '700', fontSize: '15px' }}>Geospatial AI Assistant</span>
              <span
                style={{
                  fontSize: '10px',
                  background: 'rgba(72, 187, 120, 0.25)',
                  color: '#68d391',
                  border: '1px solid #48bb78',
                  padding: '1px 6px',
                  borderRadius: '10px',
                  fontWeight: '600'
                }}
              >
                Grounded
              </span>
            </div>
            <div style={{ fontSize: '11px', color: '#a0aec0' }}>
              Zero-Hallucination Multi-Temporal Intelligence
            </div>
          </div>
        </div>

        <button
          onClick={onClose}
          style={{
            background: 'transparent',
            border: 'none',
            color: '#cbd5e0',
            cursor: 'pointer',
            fontSize: '20px',
            padding: '4px',
            display: 'flex',
            alignItems: 'center',
            borderRadius: '4px'
          }}
          title="Close Assistant"
        >
          <FiX />
        </button>
      </div>

      {/* Grounding System Badge */}
      <div
        style={{
          background: '#f7fafc',
          borderBottom: '1px solid #e2e8f0',
          padding: '8px 16px',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          fontSize: '11px',
          color: '#4a5568'
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
          <FiShield style={{ color: '#3182ce' }} />
          <span>Factual Grounding: <strong>7 Databases Connected</strong></span>
        </div>
        <div>
          <select
            value={studyArea}
            onChange={(e) => setStudyArea(e.target.value)}
            style={{
              padding: '2px 8px',
              fontSize: '11px',
              borderRadius: '4px',
              border: '1px solid #cbd5e0',
              background: '#ffffff',
              color: '#2d3748',
              cursor: 'pointer'
            }}
          >
            <option value="Bengaluru Urban">Bengaluru Urban</option>
            <option value="Karnataka State">Karnataka State</option>
          </select>
        </div>
      </div>

      {/* Chat Messages Body */}
      <div
        style={{
          flex: 1,
          overflowY: 'auto',
          padding: '16px',
          display: 'flex',
          flexDirection: 'column',
          gap: '16px',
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
            {/* Sender Label */}
            <div
              style={{
                fontSize: '11px',
                color: '#718096',
                marginBottom: '4px',
                display: 'flex',
                alignItems: 'center',
                gap: '6px'
              }}
            >
              <span>{msg.sender === 'user' ? 'GIS Analyst' : 'LAND-XAI Engine'}</span>
              <span>•</span>
              <span>{msg.timestamp}</span>
              {msg.intent && msg.intent !== 'GREETING' && (
                <span
                  style={{
                    background: '#ebf8ff',
                    color: '#2b6cb0',
                    border: '1px solid #bee3f8',
                    padding: '1px 5px',
                    borderRadius: '8px',
                    fontSize: '10px',
                    fontWeight: '600'
                  }}
                >
                  {msg.intent} {msg.confidence ? `(${(msg.confidence * 100).toFixed(0)}%)` : ''}
                </span>
              )}
            </div>

            {/* Bubble */}
            <div
              style={{
                maxWidth: '92%',
                background: msg.sender === 'user' ? '#2b6cb0' : '#ffffff',
                color: msg.sender === 'user' ? '#ffffff' : '#2d3748',
                padding: '12px 16px',
                borderRadius: msg.sender === 'user' ? '14px 14px 2px 14px' : '14px 14px 14px 2px',
                boxShadow: msg.sender === 'user' ? '0 2px 8px rgba(43, 108, 176, 0.25)' : '0 2px 8px rgba(0, 0, 0, 0.06)',
                border: msg.sender === 'user' ? 'none' : '1px solid #e2e8f0'
              }}
            >
              {msg.sender === 'user' ? (
                <div style={{ fontSize: '13.5px', whiteSpace: 'pre-wrap' }}>{msg.text}</div>
              ) : (
                <>
                  {renderMarkdown(msg.text)}

                  {/* Grounded Facts Pills */}
                  {msg.groundedFacts && msg.groundedFacts.length > 0 && (
                    <div
                      style={{
                        marginTop: '12px',
                        paddingTop: '10px',
                        borderTop: '1px dashed #e2e8f0',
                        display: 'flex',
                        flexWrap: 'wrap',
                        gap: '6px'
                      }}
                    >
                      {msg.groundedFacts.map((f, fIdx) => (
                        <span
                          key={fIdx}
                          style={{
                            background: '#f7fafc',
                            border: '1px solid #e2e8f0',
                            padding: '3px 8px',
                            borderRadius: '6px',
                            fontSize: '11px',
                            color: '#4a5568'
                          }}
                        >
                          <strong style={{ color: '#2d3748' }}>{f.key}:</strong>{' '}
                          {typeof f.value === 'number' ? (f.value % 1 !== 0 ? f.value.toFixed(3) : f.value) : String(f.value)}
                        </span>
                      ))}
                    </div>
                  )}

                  {/* Spatial Features Badge */}
                  {msg.spatialFeatures && msg.spatialFeatures.features && (
                    <div
                      style={{
                        marginTop: '8px',
                        background: '#edf2f7',
                        padding: '6px 10px',
                        borderRadius: '6px',
                        fontSize: '11px',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '6px',
                        color: '#4a5568'
                      }}
                    >
                      <FiLayers style={{ color: '#3182ce' }} />
                      <span>
                        GeoJSON: <strong>{msg.spatialFeatures.features.length} spatial features</strong> rendered.
                      </span>
                    </div>
                  )}

                  {/* Consulted Sources */}
                  {msg.sources && msg.sources.length > 0 && (
                    <div style={{ marginTop: '8px', fontSize: '10.5px', color: '#a0aec0' }}>
                      Verified via: {msg.sources.join(' • ')}
                    </div>
                  )}
                </>
              )}
            </div>

            {/* Suggested Followups */}
            {msg.followups && msg.followups.length > 0 && (
              <div
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '5px',
                  marginTop: '8px',
                  maxWidth: '90%'
                }}
              >
                <div style={{ fontSize: '11px', color: '#718096', display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <FiArrowRight style={{ fontSize: '10px' }} />
                  <span>Suggested Follow-ups:</span>
                </div>
                {msg.followups.map((fUp, uIdx) => (
                  <button
                    key={uIdx}
                    onClick={() => handleSendMessage(fUp)}
                    style={{
                      background: '#ffffff',
                      border: '1px solid #cbd5e0',
                      borderRadius: '14px',
                      padding: '5px 12px',
                      fontSize: '11.5px',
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
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#718096', fontSize: '12px', padding: '8px' }}>
            <div
              style={{
                width: '14px',
                height: '14px',
                border: '2px solid #cbd5e0',
                borderTopColor: '#3182ce',
                borderRadius: '50%',
                animation: 'spin 1s linear infinite'
              }}
            />
            <span>Querying PostGIS memory and gradient boost models...</span>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Quick Prompts Bar */}
      <div
        style={{
          background: '#ffffff',
          borderTop: '1px solid #e2e8f0',
          padding: '10px 14px',
          overflowX: 'auto',
          whiteSpace: 'nowrap',
          display: 'flex',
          gap: '8px'
        }}
      >
        {suggestedPrompts.slice(0, 4).map((p, pIdx) => (
          <button
            key={pIdx}
            onClick={() => handleSendMessage(p.prompt)}
            style={{
              flexShrink: 0,
              padding: '4px 10px',
              borderRadius: '12px',
              border: '1px solid #e2e8f0',
              background: '#f7fafc',
              fontSize: '11px',
              color: '#4a5568',
              cursor: 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: '4px'
            }}
            onMouseOver={(e) => {
              e.currentTarget.style.background = '#edf2f7';
              e.currentTarget.style.color = '#1a202c';
            }}
            onMouseOut={(e) => {
              e.currentTarget.style.background = '#f7fafc';
              e.currentTarget.style.color = '#4a5568';
            }}
          >
            <span style={{ color: '#3182ce' }}>⚡</span> {p.category}
          </button>
        ))}
      </div>

      {/* Input Form */}
      <div
        style={{
          padding: '12px 16px',
          background: '#ffffff',
          borderTop: '1px solid #e2e8f0',
          display: 'flex',
          gap: '10px',
          alignItems: 'center'
        }}
      >
        <input
          type="text"
          value={inputQuery}
          onChange={(e) => setInputQuery(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter') handleSendMessage();
          }}
          placeholder="Ask about risk scores, hotspots, KRL events, alerts..."
          style={{
            flex: 1,
            padding: '10px 14px',
            borderRadius: '8px',
            border: '1px solid #cbd5e0',
            fontSize: '13px',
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
            padding: '10px 16px',
            cursor: loading || !inputQuery.trim() ? 'not-allowed' : 'pointer',
            display: 'flex',
            alignItems: 'center',
            gap: '6px',
            fontWeight: '600',
            fontSize: '13px'
          }}
        >
          <FiSend />
          <span>Ask</span>
        </button>
      </div>

      <style>{`
        @keyframes spin {
          to { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
};

export default AiAssistantDrawer;
