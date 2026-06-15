import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

export const questionApi = {
  list: (level) => api.get('/questions', { params: level ? { level } : {} }),
  count: () => api.get('/questions/count'),
  get: (id) => api.get(`/questions/${id}`),
  create: (data) => api.post('/questions', data),
  update: (id, data) => api.put(`/questions/${id}`, data),
  delete: (id) => api.delete(`/questions/${id}`),
}

export const gameApi = {
  start: (data) => api.post('/game/start', data),
  submit: (data) => api.post('/game/submit', data),
  finish: (data) => api.post('/game/finish', data),
  session: (id) => api.get(`/game/session/${id}`),
}

export const recordApi = {
  list: (params) => api.get('/records', { params }),
  leaderboard: (params) => api.get('/records/leaderboard', { params }),
  clear: () => api.delete('/records'),
}

export const systemApi = {
  config: () => api.get('/system/config'),
  updateConfig: (data) => api.put('/system/config', data),
  logs: (count) => api.get('/system/logs', { params: { count } }),
  health: () => api.get('/system/health'),
}
