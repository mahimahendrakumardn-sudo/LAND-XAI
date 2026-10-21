import React, { useState, useEffect } from 'react';
import { lulcApi } from '../services/mlApi';
import { 
  MdPsychology, MdLayers, MdScience, MdCheckCircle, 
  MdSpeed, MdWarning, MdCompareArrows, MdRefresh, MdPieChart
} from 'react-icons/md';
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Cell, PieChart as RechartsPie, Pie } from 'recharts';

const PRESET_LOCATIONS = [
  {
    name: 'Whitefield Tech Corridor (Built-up)',
    features: [0.12, 0.14, 0.16, 0.18, 0.35, 0.28, 0.05, -0.22, 0.32, 0.12, 0.08, -0.42],
    expected: 'Built-up'
  },
  {
    name: 'Bellandur Lake & Wetland (Water)',
    features: [0.06, 0.08, 0.04, 0.02, 0.01, 0.005, -0.33, 0.60, -0.33, -0.22, -0.15, 0.78],
    expected: 'Water'
  },
  {
    name: 'Bannerghatta National Park (Tree/Forest)',
    features: [0.02, 0.04, 0.03, 0.55, 0.11, 0.05, 0.89, -0.86, -0.67, -0.55, 0.85, -0.47],
    expected: 'Tree/Forest'
  },
  {
    name: 'Hessarghatta Biome (Grassland)',
    features: [0.06, 0.08, 0.09, 0.32, 0.18, 0.13, 0.42, -0.50, -0.28, -0.12, 0.38, -0.25],
    expected: 'Grassland'
  },
  {
    name: 'Mandya Agricultural Basin (Cropland)',
    features: [0.03, 0.06, 0.05, 0.46, 0.14, 0.08, 0.68, -0.72, -0.52, -0.35, 0.62, -0.38],
    expected: 'Cropland'
  },
  {
    name: 'Devanahalli Airport Fringe (Bare Soil)',
    features: [0.12, 0.16, 0.24, 0.22, 0.38, 0.32, -0.04, -0.16, 0.26, 0.18, 0.04, -0.38],
    expected: 'Bare/Sparse land'
  }
];

const LulcClassification = () => {
  const [activeTab, setActiveTab] = useState('inference'); // 'inference' | 'scene' | 'benchmark'
  const [models, setModels] = useState([]);
  const [classes, setClasses] = useState([]);
  const [activeModelName, setActiveModelName] = useState('random_forest');
  const [loadingModels, setLoadingModels] = useState(false);

  // Inference State
  const [selectedPreset, setSelectedPreset] = useState(0);
  const [customFeatures, setCustomFeatures] = useState([...PRESET_LOCATIONS[0].features]);
  const [inferring, setInferring] = useState(false);
  const [predictionResult, setPredictionResult] = useState(null);

  // Scene Simulation State
  const [sceneId, setSceneId] = useState('S2A_MSIL2A_20240315_T43PHQ');
  const [gridSize, setGridSize] = useState(20);
  const [classifyingScene, setClassifyingScene] = useState(false);
  const [sceneResult, setSceneResult] = useState(null);

  // Benchmark State
  const [benchmarkMetrics, setBenchmarkMetrics] = useState(null);

  // Load initial data
  const fetchData = async () => {
    setLoadingModels(true);
    try {
      const [modelsData, classesData, benchmarkData] = await Promise.all([
        lulcApi.getModels(),
        lulcApi.getClasses(),
        lulcApi.getBenchmarkMetrics()
      ]);
      setModels(modelsData);
      setClasses(classesData);
      setBenchmarkMetrics(benchmarkData);
      
      const currentActive = modelsData.find(m => m.is_active);
      if (currentActive) {
        setActiveModelName(currentActive.model_name);
      }
    } catch (err) {
      console.error('Error fetching LULC data:', err);
    } finally {
      setLoadingModels(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  // Handle switching active model
  const handleSetActiveModel = async (modelName) => {
    try {
      await lulcApi.setActiveModel(modelName);
      setActiveModelName(modelName);
      // Refresh models list
      const updatedModels = await lulcApi.getModels();
      setModels(updatedModels);
    } catch (err) {
      console.error('Error setting active model:', err);
    }
  };

  // Run live point classification
  const handleRunInference = async (feats = customFeatures) => {
    setInferring(true);
    try {
      const res = await lulcApi.classifyPoint(feats, activeModelName);
      setPredictionResult(res);
    } catch (err) {
      console.error('Inference error:', err);
    } finally {
      setInferring(false);
    }
  };

  // Handle preset click
  const handleSelectPreset = (idx) => {
    setSelectedPreset(idx);
    const feats = PRESET_LOCATIONS[idx].features;
    setCustomFeatures([...feats]);
    handleRunInference(feats);
  };

  // Run 2D scene classification
  const handleRunSceneClassification = async () => {
    setClassifyingScene(true);
    try {
      const res = await lulcApi.classifyScene(sceneId, gridSize, activeModelName);
      setSceneResult(res);
    } catch (err) {
      console.error('Scene classification error:', err);
    } finally {
      setClassifyingScene(false);
    }
  };

  // Prepare chart data for probabilities
  const probChartData = predictionResult?.probabilities ? 
    Object.entries(predictionResult.probabilities).map(([name, prob]) => {
      const cObj = classes.find(c => c.name === name);
      return {
        name,
        probability: Math.round(prob * 100),
        color: cObj ? cObj.color : '#8884d8'
      };
    }) : [];

  return (
    <div style={{ padding: '1.5rem', maxWidth: '1400px', margin: '0 auto' }}>
      {/* Top Banner */}
      <div style={{ 
        display: 'flex', justifyContent: 'space-between', alignItems: 'center', 
        marginBottom: '1.5rem', background: '#ffffff', padding: '1.25rem 1.5rem',
        borderRadius: '8px', border: '1px solid #e0e0e0', boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
      }}>
        <div>
          <h1 style={{ margin: '0 0 0.25rem 0', fontSize: '1.6rem', color: '#1a1a2e', display: 'flex', alignItems: 'center', gap: '0.6rem' }}>
            <MdPsychology style={{ color: '#1a73e8' }} /> Phase 4: AI LULC Extraction & Uncertainty
          </h1>
          <p style={{ margin: 0, color: '#666', fontSize: '0.9rem' }}>
            Multi-model classification suite (Random Forest, XGBoost, Prithvi-EO Representation) calibrated on Karnataka Sentinel-2 surface reflectance benchmarks.
          </p>
        </div>
        <button 
          onClick={fetchData} 
          disabled={loadingModels}
          style={{ 
            display: 'flex', alignItems: 'center', gap: '0.4rem', padding: '0.5rem 1rem', 
            borderRadius: '6px', border: '1px solid #ccc', background: '#fff', cursor: 'pointer',
            fontSize: '0.85rem', fontWeight: 500
          }}
        >
          <MdRefresh /> Refresh Models
        </button>
      </div>

      {/* Model Cards Grid */}
      <div style={{ 
        display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', 
        gap: '1rem', marginBottom: '1.5rem' 
      }}>
        {models.map(m => {
          const isActive = m.model_name === activeModelName;
          const acc = m.metrics?.overall_accuracy ? (m.metrics.overall_accuracy * 100).toFixed(1) : 'N/A';
          const iou = m.metrics?.mean_iou ? (m.metrics.mean_iou * 100).toFixed(1) : 'N/A';
          const f1 = m.metrics?.f1_score ? (m.metrics.f1_score * 100).toFixed(1) : 'N/A';

          return (
            <div 
              key={m.model_name}
              style={{
                background: '#ffffff',
                border: isActive ? '2px solid #1a73e8' : '1px solid #e0e0e0',
                borderRadius: '8px',
                padding: '1.25rem',
                boxShadow: isActive ? '0 2px 8px rgba(26,115,232,0.15)' : '0 1px 3px rgba(0,0,0,0.05)',
                position: 'relative'
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem' }}>
                <div>
                  <h3 style={{ margin: '0 0 0.2rem 0', textTransform: 'capitalize', fontSize: '1.15rem', color: '#1a1a2e' }}>
                    {m.model_name.replace('_', ' ')}
                  </h3>
                  <span style={{ fontSize: '0.8rem', color: '#777', background: '#f0f0f0', padding: '0.15rem 0.4rem', borderRadius: '4px' }}>
                    Version: {m.version} | {m.model_type}
                  </span>
                </div>
                {isActive ? (
                  <span style={{ 
                    display: 'flex', alignItems: 'center', gap: '0.25rem', background: '#e6f4ea', 
                    color: '#137333', padding: '0.2rem 0.6rem', borderRadius: '12px', fontSize: '0.75rem', fontWeight: 600 
                  }}>
                    <MdCheckCircle /> Active
                  </span>
                ) : (
                  <button 
                    onClick={() => handleSetActiveModel(m.model_name)}
                    style={{
                      background: '#f8f9fa', border: '1px solid #ccc', padding: '0.25rem 0.6rem',
                      borderRadius: '4px', fontSize: '0.75rem', cursor: 'pointer', fontWeight: 500
                    }}
                  >
                    Set Active
                  </button>
                )}
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '0.5rem', background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px' }}>
                <div style={{ textAlign: 'center' }}>
                  <div style={{ fontSize: '0.75rem', color: '#666' }}>Accuracy</div>
                  <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: '#1a73e8' }}>{acc}%</div>
                </div>
                <div style={{ textAlign: 'center', borderLeft: '1px solid #ddd', borderRight: '1px solid #ddd' }}>
                  <div style={{ fontSize: '0.75rem', color: '#666' }}>Mean IoU</div>
                  <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: '#34a853' }}>{iou}%</div>
                </div>
                <div style={{ textAlign: 'center' }}>
                  <div style={{ fontSize: '0.75rem', color: '#666' }}>F1 Score</div>
                  <div style={{ fontSize: '1.2rem', fontWeight: 'bold', color: '#f2994a' }}>{f1}%</div>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Tabs Navigation */}
      <div style={{ display: 'flex', gap: '0.5rem', borderBottom: '2px solid #e0e0e0', marginBottom: '1.5rem' }}>
        <button 
          onClick={() => setActiveTab('inference')}
          style={{
            padding: '0.75rem 1.25rem', border: 'none', background: 'none', cursor: 'pointer',
            fontSize: '0.95rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.5rem',
            borderBottom: activeTab === 'inference' ? '3px solid #1a73e8' : '3px solid transparent',
            color: activeTab === 'inference' ? '#1a73e8' : '#666',
            marginBottom: '-2px'
          }}
        >
          <MdSpeed /> Live Multi-Spectral Inference & Uncertainty
        </button>
        <button 
          onClick={() => setActiveTab('scene')}
          style={{
            padding: '0.75rem 1.25rem', border: 'none', background: 'none', cursor: 'pointer',
            fontSize: '0.95rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.5rem',
            borderBottom: activeTab === 'scene' ? '3px solid #1a73e8' : '3px solid transparent',
            color: activeTab === 'scene' ? '#1a73e8' : '#666',
            marginBottom: '-2px'
          }}
        >
          <MdLayers /> 2D Scene Composition Simulation
        </button>
        <button 
          onClick={() => setActiveTab('benchmark')}
          style={{
            padding: '0.75rem 1.25rem', border: 'none', background: 'none', cursor: 'pointer',
            fontSize: '0.95rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.5rem',
            borderBottom: activeTab === 'benchmark' ? '3px solid #1a73e8' : '3px solid transparent',
            color: activeTab === 'benchmark' ? '#1a73e8' : '#666',
            marginBottom: '-2px'
          }}
        >
          <MdScience /> Research Benchmark & Multi-Model Validation
        </button>
      </div>

      {/* TAB 1: INFERENCE */}
      {activeTab === 'inference' && (
        <div style={{ display: 'grid', gridTemplateColumns: '1.2fr 1fr', gap: '1.5rem' }}>
          {/* Presets & Feature Input */}
          <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.5rem' }}>
            <h3 style={{ margin: '0 0 1rem 0', fontSize: '1.1rem', color: '#1a1a2e' }}>
              1. Select Spatial Signature or Observation Point
            </h3>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', marginBottom: '1.5rem' }}>
              {PRESET_LOCATIONS.map((preset, idx) => (
                <button
                  key={preset.name}
                  onClick={() => handleSelectPreset(idx)}
                  style={{
                    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                    padding: '0.75rem 1rem', borderRadius: '6px', textAlign: 'left',
                    border: selectedPreset === idx ? '2px solid #1a73e8' : '1px solid #e0e0e0',
                    background: selectedPreset === idx ? '#f0f7ff' : '#fff',
                    cursor: 'pointer'
                  }}
                >
                  <span style={{ fontWeight: 500, fontSize: '0.9rem', color: '#333' }}>{preset.name}</span>
                  <span style={{ fontSize: '0.8rem', color: '#666', background: '#e9ecef', padding: '0.15rem 0.5rem', borderRadius: '4px' }}>
                    Class: {preset.expected}
                  </span>
                </button>
              ))}
            </div>

            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
              <h4 style={{ margin: 0, fontSize: '0.95rem', color: '#555' }}>
                12-Feature Spectral Signature (Surface Reflectance & Indices)
              </h4>
              <button 
                onClick={() => handleRunInference(customFeatures)}
                disabled={inferring}
                style={{
                  background: '#1a73e8', color: '#fff', border: 'none', padding: '0.5rem 1.25rem',
                  borderRadius: '6px', cursor: 'pointer', fontWeight: 600, fontSize: '0.85rem'
                }}
              >
                {inferring ? 'Evaluating...' : `Run Inference (${activeModelName})`}
              </button>
            </div>

            <div style={{ 
              display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '0.5rem',
              background: '#f8f9fa', padding: '0.75rem', borderRadius: '6px', fontSize: '0.8rem'
            }}>
              {['blue', 'green', 'red', 'nir', 'swir1', 'swir2', 'ndvi', 'ndwi', 'ndbi', 'bsi', 'evi', 'mndwi'].map((fName, i) => (
                <div key={fName} style={{ display: 'flex', flexDirection: 'column', gap: '0.2rem' }}>
                  <span style={{ fontWeight: 600, color: '#555', textTransform: 'uppercase' }}>{fName}:</span>
                  <input 
                    type="number" 
                    step="0.01" 
                    value={customFeatures[i]} 
                    onChange={(e) => {
                      const updated = [...customFeatures];
                      updated[i] = parseFloat(e.target.value) || 0;
                      setCustomFeatures(updated);
                    }}
                    style={{ padding: '0.3rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.85rem' }}
                  />
                </div>
              ))}
            </div>
          </div>

          {/* Inference Results & Probability Distribution */}
          <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.5rem' }}>
            <h3 style={{ margin: '0 0 1rem 0', fontSize: '1.1rem', color: '#1a1a2e' }}>
              2. Classification Result & Posterior Probabilities
            </h3>

            {predictionResult ? (
              <div>
                <div style={{ 
                  display: 'flex', alignItems: 'center', justifyContent: 'space-between',
                  padding: '1rem', background: '#f8f9fa', borderRadius: '8px', marginBottom: '1.25rem',
                  borderLeft: `6px solid ${predictionResult.color}`
                }}>
                  <div>
                    <div style={{ fontSize: '0.8rem', color: '#666', textTransform: 'uppercase' }}>Predicted LULC Class</div>
                    <div style={{ fontSize: '1.6rem', fontWeight: 'bold', color: '#1a1a2e' }}>
                      {predictionResult.predicted_class}
                    </div>
                    <div style={{ fontSize: '0.8rem', color: '#888' }}>
                      Model: {predictionResult.model_used} ({predictionResult.model_version})
                    </div>
                  </div>
                  <div style={{ textAlign: 'right' }}>
                    <div style={{ fontSize: '0.8rem', color: '#666' }}>Posterior Confidence</div>
                    <div style={{ fontSize: '1.6rem', fontWeight: 'bold', color: '#137333' }}>
                      {(predictionResult.confidence * 100).toFixed(1)}%
                    </div>
                  </div>
                </div>

                {/* Shannon Entropy Uncertainty Gauge */}
                <div style={{ 
                  padding: '0.75rem 1rem', background: '#fff9e6', borderRadius: '6px', 
                  border: '1px solid #ffeeba', marginBottom: '1.25rem', display: 'flex', alignItems: 'center', gap: '0.75rem' 
                }}>
                  <MdWarning style={{ color: '#f2994a', fontSize: '1.4rem' }} />
                  <div>
                    <div style={{ fontWeight: 600, fontSize: '0.85rem', color: '#856404' }}>
                      Shannon Entropy Uncertainty: {predictionResult.uncertainty_entropy.toFixed(3)}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: '#856404' }}>
                      {predictionResult.uncertainty_entropy < 0.6 ? 
                        'High certainty: Clean spectral separation across all 6 land cover dimensions.' :
                        'Mixed spectral ambiguity: High boundary uncertainty between transitional classes.'}
                    </div>
                  </div>
                </div>

                {/* 6-Class Probability Chart */}
                <h4 style={{ margin: '0 0 0.5rem 0', fontSize: '0.9rem', color: '#555' }}>
                  6-Class Probability Distribution Matrix
                </h4>
                <div style={{ height: '220px', width: '100%' }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart layout="vertical" data={probChartData} margin={{ top: 5, right: 30, left: 80, bottom: 5 }}>
                      <XAxis type="number" domain={[0, 100]} tickFormatter={(v) => `${v}%`} />
                      <YAxis type="category" dataKey="name" tick={{ fontSize: 12 }} />
                      <Tooltip formatter={(value) => [`${value}%`, 'Posterior Probability']} />
                      <Bar dataKey="probability" radius={[0, 4, 4, 0]}>
                        {probChartData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            ) : (
              <div style={{ textAlign: 'center', padding: '3rem 1rem', color: '#888' }}>
                <MdPsychology size={48} style={{ color: '#ccc', marginBottom: '0.5rem' }} />
                <div>Click "Run Inference" or select a preset location above to evaluate.</div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* TAB 2: 2D SCENE SIMULATION */}
      {activeTab === 'scene' && (
        <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
            <div>
              <h3 style={{ margin: '0 0 0.25rem 0', fontSize: '1.2rem', color: '#1a1a2e' }}>
                2D Spatial Raster Classification & Land Distribution
              </h3>
              <p style={{ margin: 0, color: '#666', fontSize: '0.85rem' }}>
                Simulates pixel-level classification across a full spatial grid footprint with spatial correlation modeling.
              </p>
            </div>
            <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
              <input 
                type="text" 
                value={sceneId} 
                onChange={(e) => setSceneId(e.target.value)}
                style={{ padding: '0.5rem 0.75rem', borderRadius: '4px', border: '1px solid #ccc', fontSize: '0.85rem', width: '280px' }}
                placeholder="Sentinel-2 Scene ID"
              />
              <button
                onClick={handleRunSceneClassification}
                disabled={classifyingScene}
                style={{
                  background: '#1a73e8', color: '#fff', border: 'none', padding: '0.5rem 1.25rem',
                  borderRadius: '6px', cursor: 'pointer', fontWeight: 600, fontSize: '0.85rem'
                }}
              >
                {classifyingScene ? 'Classifying Grid...' : 'Run Scene Raster'}
              </button>
            </div>
          </div>

          {sceneResult && (
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1.2fr', gap: '1.5rem', marginTop: '1rem' }}>
              {/* Pie Chart of scene breakdown */}
              <div style={{ border: '1px solid #eee', borderRadius: '8px', padding: '1rem', textAlign: 'center' }}>
                <h4 style={{ margin: '0 0 1rem 0', fontSize: '1rem', color: '#333' }}>
                  Scene Land Composition Breakdown
                </h4>
                <div style={{ height: '240px', width: '100%' }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <RechartsPie>
                      <Pie 
                        data={sceneResult.distribution} 
                        dataKey="percentage" 
                        nameKey="name" 
                        cx="50%" 
                        cy="50%" 
                        outerRadius={80} 
                        label={({ name, percentage }) => `${name} ${percentage}%`}
                      >
                        {sceneResult.distribution.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip formatter={(value) => [`${value}%`, 'Percentage']} />
                    </RechartsPie>
                  </ResponsiveContainer>
                </div>
                <div style={{ fontSize: '0.85rem', color: '#666', marginTop: '0.5rem' }}>
                  Sampled Grid: {sceneResult.grid_dimensions.rows} × {sceneResult.grid_dimensions.cols} ({sceneResult.grid_dimensions.total_pixels} pixels) | Mean Confidence: {(sceneResult.mean_confidence * 100).toFixed(1)}%
                </div>
              </div>

              {/* Table Breakdown */}
              <div style={{ border: '1px solid #eee', borderRadius: '8px', padding: '1rem' }}>
                <h4 style={{ margin: '0 0 1rem 0', fontSize: '1rem', color: '#333' }}>
                  Acreage & Pixel Aggregation Table
                </h4>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem' }}>
                  <thead>
                    <tr style={{ background: '#f8f9fa', borderBottom: '2px solid #ddd', textAlign: 'left' }}>
                      <th style={{ padding: '0.6rem' }}>Class</th>
                      <th style={{ padding: '0.6rem' }}>Color</th>
                      <th style={{ padding: '0.6rem', textAlign: 'right' }}>Pixel Count</th>
                      <th style={{ padding: '0.6rem', textAlign: 'right' }}>Percentage</th>
                    </tr>
                  </thead>
                  <tbody>
                    {sceneResult.distribution.map(d => (
                      <tr key={d.name} style={{ borderBottom: '1px solid #eee' }}>
                        <td style={{ padding: '0.6rem', fontWeight: 500 }}>{d.name}</td>
                        <td style={{ padding: '0.6rem' }}>
                          <span style={{ display: 'inline-block', width: '14px', height: '14px', background: d.color, borderRadius: '3px', verticalAlign: 'middle' }}></span>
                        </td>
                        <td style={{ padding: '0.6rem', textAlign: 'right' }}>{d.pixel_count}</td>
                        <td style={{ padding: '0.6rem', textAlign: 'right', fontWeight: 'bold' }}>{d.percentage}%</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 3: RESEARCH BENCHMARK */}
      {activeTab === 'benchmark' && benchmarkMetrics && (
        <div style={{ background: '#fff', border: '1px solid #e0e0e0', borderRadius: '8px', padding: '1.5rem' }}>
          <h3 style={{ margin: '0 0 0.5rem 0', fontSize: '1.2rem', color: '#1a1a2e' }}>
            Multi-Model Performance Validation on Karnataka Sentinel-2 Benchmark
          </h3>
          <p style={{ margin: '0 0 1.5rem 0', color: '#666', fontSize: '0.85rem' }}>
            Rigorous cross-validation across 1,200 physically-calibrated surface reflectance samples with 80/20 train/validation split.
          </p>

          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.85rem', marginBottom: '2rem' }}>
            <thead>
              <tr style={{ background: '#f8f9fa', borderBottom: '2px solid #ddd', textAlign: 'left' }}>
                <th style={{ padding: '0.75rem' }}>Model Architecture</th>
                <th style={{ padding: '0.75rem' }}>Version</th>
                <th style={{ padding: '0.75rem', textAlign: 'right' }}>Overall Accuracy</th>
                <th style={{ padding: '0.75rem', textAlign: 'right' }}>Precision</th>
                <th style={{ padding: '0.75rem', textAlign: 'right' }}>Recall</th>
                <th style={{ padding: '0.75rem', textAlign: 'right' }}>F1-Score</th>
                <th style={{ padding: '0.75rem', textAlign: 'right' }}>Mean IoU (Jaccard)</th>
              </tr>
            </thead>
            <tbody>
              {models.map(m => (
                <tr key={m.model_name} style={{ borderBottom: '1px solid #eee' }}>
                  <td style={{ padding: '0.75rem', fontWeight: 600, textTransform: 'capitalize' }}>
                    {m.model_name.replace('_', ' ')}
                  </td>
                  <td style={{ padding: '0.75rem', color: '#666' }}>{m.version}</td>
                  <td style={{ padding: '0.75rem', textAlign: 'right', fontWeight: 'bold', color: '#1a73e8' }}>
                    {(m.metrics?.overall_accuracy * 100).toFixed(2)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'right' }}>
                    {(m.metrics?.precision * 100).toFixed(2)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'right' }}>
                    {(m.metrics?.recall * 100).toFixed(2)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'right', fontWeight: 'bold' }}>
                    {(m.metrics?.f1_score * 100).toFixed(2)}%
                  </td>
                  <td style={{ padding: '0.75rem', textAlign: 'right', color: '#137333', fontWeight: 'bold' }}>
                    {(m.metrics?.mean_iou * 100).toFixed(2)}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>

          {/* Standard 6-Class Specification Card */}
          <h4 style={{ margin: '0 0 0.75rem 0', fontSize: '1rem', color: '#333' }}>
            Standard 6-Class LULC Scheme & Hex Definitions
          </h4>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '0.75rem' }}>
            {classes.map(c => (
              <div 
                key={c.id} 
                style={{ 
                  display: 'flex', alignItems: 'center', gap: '0.75rem', 
                  padding: '0.75rem', border: '1px solid #eee', borderRadius: '6px',
                  background: '#fafafa' 
                }}
              >
                <div style={{ width: '20px', height: '20px', background: c.color, borderRadius: '4px' }}></div>
                <div>
                  <div style={{ fontWeight: 600, fontSize: '0.85rem' }}>{c.name} (ID: {c.id})</div>
                  <div style={{ fontSize: '0.75rem', color: '#777' }}>{c.description}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default LulcClassification;
