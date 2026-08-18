import axios from 'axios'

const api = axios.create({
  baseURL: 'http://localhost:8000',
  headers: { 'Content-Type': 'application/json' },
})

export const ticketsAPI = {
  // Create ticket — response includes `similar_tickets` and `ollama_analysis`
  create: (data) => api.post('/api/tickets', data),

  // List tickets with optional filters
  list: (params) => api.get('/api/tickets', { params }),

  // Get single ticket by ID
  get: (ticketId) => api.get(`/api/tickets/${ticketId}`),

  // Update status only (open → in_progress → closed)
  updateStatus: (ticketId, status) =>
    api.patch(`/api/tickets/${ticketId}/status`, { status }),

  // Resolve ticket with final solution → indexed in ChromaDB
  resolveTicket: (ticketId, finalSolution, userRole = 'normal_user') =>
    api.patch(`/api/tickets/${ticketId}/resolve?user_role=${userRole}`, { final_solution: finalSolution }),

  // Re-run all 3 Ollama agents on demand
  runAiAnalysis: (ticketId, userRole = 'normal_user') =>
    api.post(`/api/tickets/${ticketId}/ai-analysis?user_role=${userRole}`),

  // Standalone semantic search against ChromaDB
  searchSimilar: (subject, description, n = 3) =>
    api.get('/api/tickets/search/similar', { params: { subject, description, n } }),

  // Analytics
  getAnalytics: (params) => api.get('/api/analytics/summary', { params }),
}

export default api
