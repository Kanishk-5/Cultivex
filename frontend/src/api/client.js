import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
});

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Handle 401 — attempt token refresh
api.interceptors.response.use(
  (res) => res,
  async (err) => {
    const original = err.config;
    if (err.response?.status === 401 && !original._retry) {
      original._retry = true;
      const refreshToken = localStorage.getItem('refresh_token');
      if (refreshToken) {
        try {
          const resp = await axios.post(
            `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/v1/auth/refresh`,
            { refresh_token: refreshToken }
          );
          const { access_token, refresh_token } = resp.data;
          localStorage.setItem('access_token', access_token);
          localStorage.setItem('refresh_token', refresh_token);
          original.headers.Authorization = `Bearer ${access_token}`;
          return api(original);
        } catch {
          localStorage.clear();
          window.location.href = '/login';
        }
      } else {
        localStorage.clear();
        window.location.href = '/login';
      }
    }
    return Promise.reject(err);
  }
);

export const authAPI = {
  login:    (data) => api.post('/api/v1/auth/login', data),
  register: (data) => api.post('/api/v1/auth/register', data),
  me:       ()     => api.get('/api/v1/auth/me'),
};

export const cropAPI = {
  recommend: (data) => api.post('/api/v1/crop/recommend', data),
  history:   ()     => api.get('/api/v1/crop/history'),
};

export const diseaseAPI = {
  detect: (formData) =>
    api.post('/api/v1/disease/detect', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    }),
  history: () => api.get('/api/v1/disease/history'),
};

export const weatherAPI = {
  get: (lat, lon, lang) => api.get(`/api/v1/weather?lat=${lat}&lon=${lon}&lang=${lang || 'en'}`),
  search: (q) => api.get(`/api/v1/weather/search?q=${q}`),
};

export const marketAPI = {
  overview: ()             => api.get('/api/v1/market'),
  crop:     (name, region) => api.get(`/api/v1/market/crop/${name}?region=${region || 'All'}`),
  trend:    (name, days)   => api.get(`/api/v1/market/trend/${name}?days=${days || 30}`),
};

export const soilAPI = {
  get: (lat, lon, lang) => api.get(`/api/v1/soil?lat=${lat}&lon=${lon}&lang=${lang || 'en'}`),
};

export const ledgerAPI = {
  list:    (params) => api.get('/api/v1/ledger', { params }),
  add:     (data)   => api.post('/api/v1/ledger', data),
  delete:  (id)     => api.delete(`/api/v1/ledger/${id}`),
  summary: ()       => api.get('/api/v1/ledger/summary'),
};

export const analyticsAPI = {
  dashboardStats:      () => api.get('/api/v1/analytics/dashboard-stats'),
  cropDistribution:    () => api.get('/api/v1/analytics/crop-distribution'),
  diseaseDistribution: () => api.get('/api/v1/analytics/disease-distribution'),
};

export const chatAPI = {
  sendMessage:   (data)       => api.post('/api/v1/chat/chat', data),
  getLanguages:  ()            => api.get('/api/v1/chat/languages'),
  testVoice:    (text, lang) => api.post('/api/v1/chat/voice/output/test', { text, lang }),
};

export default api;
