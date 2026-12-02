import axios from 'axios';

const mlApiClient = axios.create({
  baseURL: '/ml-api',
  headers: { 'Content-Type': 'application/json' },
  timeout: 60000,
});

mlApiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    console.error('ML API Error:', error);
    return Promise.reject(error);
  }
);

export const satelliteApi = {
  searchBengaluru: (params) => mlApiClient.get('/satellite/search/bengaluru', { params }),
  searchKarnataka: (params) => mlApiClient.get('/satellite/search/karnataka', { params }),
  searchCustom: (body) => mlApiClient.post('/satellite/search', body),
  getSources: () => mlApiClient.get('/satellite/sources'),
  getMetadata: (source, sceneId) => mlApiClient.get(`/satellite/metadata/${source}/${sceneId}`),
};

export const preprocessingApi = {
  getPipeline: () => mlApiClient.get('/preprocessing/pipeline'),
  processObservation: (data) => mlApiClient.post('/preprocessing/process', data),
  getJobStatus: (jobId) => mlApiClient.get(`/preprocessing/status/${jobId}`),
  listJobs: (limit = 10) => mlApiClient.get(`/preprocessing/jobs?limit=${limit}`),
};

export const datacubeApi = {
  getSummary: (cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.get(`/datacube/summary?cube_id=${cubeId}`),
  getUnits: (cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.get(`/datacube/units?cube_id=${cubeId}`),
  getUnit: (locationId, cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.get(`/datacube/unit/${locationId}?cube_id=${cubeId}`),
  getTimeSeries: (locationId, cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.get(`/datacube/timeseries/${locationId}?cube_id=${cubeId}`),
  getSlice: (year, cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.get(`/datacube/slice/${year}?cube_id=${cubeId}`),
};

export const alertApi = {
  getStats: () => mlApiClient.get('/alerts/stats'),
  getAll: (params) => mlApiClient.get('/alerts', { params }),
  getZonesStatus: () => mlApiClient.get('/alerts/zones-status'),
  scanZones: (data) => mlApiClient.post('/alerts/scan-zones', data),
  getById: (id) => mlApiClient.get(`/alerts/${id}`),
  acknowledge: (id) => mlApiClient.put(`/alerts/${id}/acknowledge`),
  resolve: (id) => mlApiClient.put(`/alerts/${id}/resolve`),
  testAlert: (data) => mlApiClient.post('/alerts/test', data),
  sendSms: (id) => mlApiClient.post(`/alerts/${id}/send`),
  getRecipients: () => mlApiClient.get('/alert-recipients'),
  createRecipient: (data) => mlApiClient.post('/alert-recipients', data),
  updateRecipient: (id, data) => mlApiClient.put(`/alert-recipients/${id}`, data),
  deleteRecipient: (id) => mlApiClient.delete(`/alert-recipients/${id}`),
  sendTestToRecipient: (id) => mlApiClient.post(`/alert-recipients/${id}/send-test`),
  getNotifications: () => mlApiClient.get('/notifications'),
};

export const lulcApi = {
  getClasses: () => mlApiClient.get('/lulc/classes'),
  getFeatures: () => mlApiClient.get('/lulc/features'),
  getModels: () => mlApiClient.get('/lulc/models'),
  setActiveModel: (modelName) => mlApiClient.post('/lulc/active-model', { model_name: modelName }),
  classifyPoint: (features, modelName) => mlApiClient.post('/lulc/classify/point', { features, model_name: modelName }),
  classifyUnit: (payload) => mlApiClient.post('/lulc/classify/unit', payload),
  classifyScene: (sceneId, gridSize = 20, modelName = null) => mlApiClient.post('/lulc/classify/scene', { scene_id: sceneId, grid_size: gridSize, model_name: modelName }),
  getBenchmarkMetrics: () => mlApiClient.get('/lulc/benchmark-metrics'),
};

export const changeApi = {
  getTypes: () => mlApiClient.get('/change/types'),
  getPersistenceLevels: () => mlApiClient.get('/change/persistence-levels'),
  getTrajectories: (cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.get(`/change/trajectories?cube_id=${cubeId}`),
  getTrajectory: (locationId, cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.get(`/change/trajectory/${locationId}?cube_id=${cubeId}`),
  detectCustom: (payload) => mlApiClient.post('/change/detect', payload),
  detectPairwise: (payload) => mlApiClient.post('/change/detect/pairwise', payload),
  getSummary: (cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.get(`/change/summary?cube_id=${cubeId}`),
};

export const verificationApi = {
  getCriteria: () => mlApiClient.get('/verification/criteria'),
  getUnits: (cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.get(`/verification/units?cube_id=${cubeId}`),
  getUnit: (locationId, cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.get(`/verification/unit/${locationId}?cube_id=${cubeId}`),
  verifyCustom: (payload) => mlApiClient.post('/verification/verify', payload),
  getSummary: (cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.get(`/verification/summary?cube_id=${cubeId}`),
};

export const eventsApi = {
  getAll: (params) => mlApiClient.get('/events', { params }),
  getSummary: () => mlApiClient.get('/events/summary'),
  getByCode: (eventCode) => mlApiClient.get(`/events/${eventCode}`),
  create: (data) => mlApiClient.post('/events', data),
  generateFromVerification: (cubeId = 'CUBE-BLR-2022-2026') => mlApiClient.post(`/events/generate?cube_id=${cubeId}`),
  exportCsvUrl: (filters = {}) => {
    const params = new URLSearchParams();
    if (filters.change_type && filters.change_type !== 'ALL') params.append('change_type', filters.change_type);
    if (filters.persistence_level && filters.persistence_level !== 'ALL') params.append('persistence_level', filters.persistence_level);
    if (filters.min_severity) params.append('min_severity', filters.min_severity);
    return `/ml-api/events/export/csv?${params.toString()}`;
  },
  exportGeoJson: (params) => mlApiClient.get('/events/export/geojson', { params }),
};

export const memoryApi = {
  getStats: () => mlApiClient.get('/memory/stats'),
  getUnitTimeline: (locationId) => mlApiClient.get(`/memory/unit/${locationId}`),
  getNeighbors: (locationId, radiusKm = 25.0) => mlApiClient.get(`/memory/neighbors/${locationId}?radius_km=${radiusKm}`),
  query: (params) => mlApiClient.get('/memory/query', { params }),
  appendRecord: (data) => mlApiClient.post('/memory/record', data),
};

export const uncertaintyApi = {
  getWeights: () => mlApiClient.get('/uncertainty/weights'),
  getSummary: () => mlApiClient.get('/uncertainty/summary'),
  getUnitUncertainty: (locationId) => mlApiClient.get(`/uncertainty/unit/${locationId}`),
  evaluate: (payload) => mlApiClient.post('/uncertainty/evaluate', payload),
};

export const transitionApi = {
  getMatrix: (params) => mlApiClient.get('/transitions/matrix', { params }),
  getStatistics: (params) => mlApiClient.get('/transitions/statistics', { params }),
  getNetFlux: (params) => mlApiClient.get('/transitions/net-change', { params }),
  computeCustom: (payload) => mlApiClient.post('/transitions/compute', payload),
};

export const riskApi = {
  getStations: (params) => mlApiClient.get('/risk/stations', { params }),
  getStation: (id, params) => mlApiClient.get(`/risk/station/${id}`, { params }),
  getSummary: (params) => mlApiClient.get('/risk/summary', { params }),
  getFeatures: () => mlApiClient.get('/risk/features'),
  getModels: () => mlApiClient.get('/risk/models'),
  predictCustom: (data) => mlApiClient.post('/risk/predict', data),
};

export const hotspotApi = {
  getAll: (params) => mlApiClient.get('/hotspots', { params }),
  getById: (id) => mlApiClient.get(`/hotspots/${id}`),
  getSummary: () => mlApiClient.get('/hotspots/summary'),
  getGeoJson: (params) => mlApiClient.get('/hotspots/geojson', { params }),
  detect: (data) => mlApiClient.post('/hotspots/detect', data),
};

export const explainApi = {
  getMethods: () => mlApiClient.get('/explain/methods'),
  getStation: (stationId, params) => mlApiClient.get(`/explain/station/${stationId}`, { params }),
  getGlobal: (params) => mlApiClient.get('/explain/global', { params }),
  explainInstance: (data) => mlApiClient.post('/explain/instance', data),
  counterfactual: (data) => mlApiClient.post('/explain/counterfactual', data),
};

export const earlyWarningApi = {
  getRules: () => mlApiClient.get('/early-warning/rules'),
  getRule: (ruleId) => mlApiClient.get(`/early-warning/rules/${ruleId}`),
  updateRule: (ruleId, data) => mlApiClient.put(`/early-warning/rules/${ruleId}`, data),
  resetRules: () => mlApiClient.post('/early-warning/rules/reset'),
  evaluate: (payload = {}) => mlApiClient.post('/early-warning/evaluate', payload),
  getTriggers: (params) => mlApiClient.get('/early-warning/triggers', { params }),
  getMetrics: () => mlApiClient.get('/early-warning/summary'),
  simulate: (data) => mlApiClient.post('/early-warning/simulate', data),
  acknowledgeTrigger: (triggerId) => mlApiClient.put(`/early-warning/triggers/${triggerId}/acknowledge`),
  resolveTrigger: (triggerId) => mlApiClient.put(`/early-warning/triggers/${triggerId}/resolve`),
};

export const pipelineApi = {
  getVersioning: () => mlApiClient.get('/pipeline/versioning'),
  getJobs: () => mlApiClient.get('/pipeline/jobs'),
  getJob: (jobId) => mlApiClient.get(`/pipeline/jobs/${jobId}`),
  getLineage: (params) => mlApiClient.get('/pipeline/lineage', { params }),
  ingestObservation: (payload) => mlApiClient.post('/pipeline/ingest', payload),
  triggerRecalculation: (params) => mlApiClient.post('/pipeline/trigger-recalculation', null, { params }),
  autoUpdateKarnataka: (params) => mlApiClient.post('/pipeline/auto-update-karnataka', null, { params }),
  getAutoUpdateStatus: () => mlApiClient.get('/pipeline/auto-update-status'),
  toggleAutoUpdate: (params) => mlApiClient.post('/pipeline/auto-update-toggle', null, { params }),
};

export const gisApi = {
  getTimeline: () => mlApiClient.get('/gis/timeline'),
  getLayers: (params) => mlApiClient.get('/gis/layers', { params }),
  inspectPoint: (data) => mlApiClient.post('/gis/inspect', data),
  compareBiTemporal: (data) => mlApiClient.post('/gis/bitemporal', data),
};

export const assistantApi = {
  query: (data) => mlApiClient.post('/assistant/query', data),
  getCapabilities: () => mlApiClient.get('/assistant/capabilities'),
  getSuggestedPrompts: () => mlApiClient.get('/assistant/suggested-prompts'),
};

export const validationApi = {
  getMetrics: () => mlApiClient.get('/validation/metrics'),
  getConfusionMatrix: (model = 'random_forest') => mlApiClient.get(`/validation/confusion-matrix?model=${model}`),
  getPontius: (model = 'random_forest') => mlApiClient.get(`/validation/pontius?model=${model}`),
  backtest: (payload) => mlApiClient.post('/validation/backtest', payload),
  getRocAuc: () => mlApiClient.get('/validation/roc-auc'),
  getReport: (studyArea = 'Bengaluru Urban') => mlApiClient.get(`/validation/report?study_area=${encodeURIComponent(studyArea)}`),
};

export const authApi = {
  login: (credentials) => mlApiClient.post('/auth/login', credentials),
  getMe: () => mlApiClient.get('/auth/me'),
  getUsers: () => mlApiClient.get('/auth/users'),
  getLogs: (limit = 20) => mlApiClient.get(`/auth/logs?limit=${limit}`),
};

export const databaseApi = {
  getStats: () => mlApiClient.get('/database/stats'),
  getTransactions: (limit = 25) => mlApiClient.get(`/database/transactions?limit=${limit}`),
  benchmarkWrite: () => mlApiClient.post('/database/write-benchmark'),
  getTable: (tableName, limit = 25) => mlApiClient.get(`/database/tables/${tableName}?limit=${limit}`),
  runQuery: (sql) => mlApiClient.post('/database/query', { sql }),
};

export default mlApiClient;

