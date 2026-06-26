import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 70000, // generous timeout to accommodate local Ollama inference
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const message =
      error.response?.data?.detail ||
      error.response?.data?.message ||
      error.message ||
      'An unexpected error occurred. Please try again.'
    return Promise.reject(new Error(message))
  }
)

// ---------------- MATERIALS ----------------

export const materialsApi = {
  list: (category) => apiClient.get('/materials', { params: category ? { category } : {} }),
  categories: () => apiClient.get('/materials/categories'),
  search: (q) => apiClient.get('/materials/search', { params: { q } }),
  filter: (filters) => apiClient.post('/materials/filter', filters),
  compare: (materialNames) => apiClient.post('/materials/compare', { material_names: materialNames }),
  getById: (id) => apiClient.get(`/materials/${id}`),
  create: (payload) => apiClient.post('/materials', payload),
  update: (id, payload) => apiClient.put(`/materials/${id}`, payload),
  remove: (id) => apiClient.delete(`/materials/${id}`),
}

// ---------------- CHAT ----------------

export const chatApi = {
  send: (message, sessionId, history, conversationId) =>
    apiClient.post('/chat', { message, session_id: sessionId, history, conversation_id: conversationId }),
  listConversations: (sessionId) => apiClient.get('/chat/conversations', { params: { session_id: sessionId } }),
  getConversation: (id) => apiClient.get(`/chat/conversations/${id}`),
  deleteConversation: (id) => apiClient.delete(`/chat/conversations/${id}`),
}

// ---------------- ANALYSIS / PROJECTS / REPORTS ----------------

export const analysisApi = {
  analyzeProduct: (productDescription, sessionId, constraints) =>
    apiClient.post('/analysis/product', {
      product_description: productDescription,
      session_id: sessionId,
      constraints,
    }),
  listProjects: (sessionId) => apiClient.get('/analysis/projects', { params: { session_id: sessionId } }),
  getProject: (id) => apiClient.get(`/analysis/projects/${id}`),
  deleteProject: (id) => apiClient.delete(`/analysis/projects/${id}`),
  generateReport: (title, materialNames, sessionId) =>
    apiClient.post('/analysis/report', { title, material_names: materialNames, session_id: sessionId }),
}

// ---------------- SAVED ANALYSES ----------------

export const savedApi = {
  save: (payload) => apiClient.post('/saved', payload),
  list: (sessionId) => apiClient.get('/saved', { params: { session_id: sessionId } }),
  getById: (id) => apiClient.get(`/saved/${id}`),
  remove: (id) => apiClient.delete(`/saved/${id}`),
}

export default apiClient
