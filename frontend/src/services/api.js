import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

const apiClient = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Request interceptor
apiClient.interceptors.response.use(
  (response) => response.data,
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

export const healthApi = {
  check: () => apiClient.get('/health'),
};

export const studyAreaApi = {
  getAll: () => apiClient.get('/study-areas'),
  getById: (id) => apiClient.get(`/study-areas/${id}`),
  getByType: (type) => apiClient.get(`/study-areas/type/${type}`),
};

export const satelliteApi = {
  getObservations: (params) => apiClient.get('/satellite/observations', { params }),
};

export const lulcApi = {
  getDistribution: (studyAreaId) => apiClient.get(`/lulc/distribution/${studyAreaId}`),
  getPredictions: (params) => apiClient.get('/lulc/predictions', { params }),
};

export const changeEventApi = {
  getAll: (params) => apiClient.get('/change-events', { params }),
  getById: (id) => apiClient.get(`/change-events/${id}`),
};

export const alertApi = {
  getAll: (params) => apiClient.get('/alerts', { params }),
  getActive: () => apiClient.get('/alerts/active'),
  acknowledge: (id) => apiClient.put(`/alerts/${id}/acknowledge`),
  resolve: (id) => apiClient.put(`/alerts/${id}/resolve`),
};

export const dashboardApi = {
  getSummary: () => apiClient.get('/dashboard/summary'),
};

export const transitionApi = {
  getMatrix: (params) => apiClient.get('/transitions/matrix', { params }),
  getStatistics: (params) => apiClient.get('/transitions/statistics', { params }),
};

export const riskApi = {
  getPredictions: (params) => apiClient.get('/risk/predictions', { params }),
  getHotspots: (params) => apiClient.get('/risk/hotspots', { params }),
};

export const assistantApi = {
  query: (question) => apiClient.post('/assistant/query', { question }),
};

export default apiClient;
