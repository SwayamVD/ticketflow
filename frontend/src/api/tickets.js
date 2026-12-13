import client from "./client";

/**
 * Submit a new support ticket.
 * @param {{ subject: string, description: string, user_email?: string }} payload
 */
export async function submitTicket(payload) {
  const { data } = await client.post("/api/tickets", {
    subject: payload.subject,
    description: payload.description,
    user_email: payload.user_email || undefined,
    user_role: "support_engineer", // using support_engineer so the app has full access
  });
  return data;
}

/**
 * Fetch all tickets with optional filters.
 * @param {{ status?: string, category?: string, priority?: string, limit?: number }} filters
 */
export async function listTickets(filters = {}) {
  const params = { user_role: "support_engineer", limit: 100, ...filters };
  // Remove undefined values
  Object.keys(params).forEach((k) => params[k] === undefined && delete params[k]);
  const { data } = await client.get("/api/tickets", { params });
  return data;
}

/**
 * Fetch a single ticket by ID.
 * @param {string} ticketId
 */
export async function getTicket(ticketId) {
  const { data } = await client.get(`/api/tickets/${ticketId}`);
  return data;
}

/**
 * Update ticket status.
 * @param {string} ticketId
 * @param {string} status  open | in_progress | resolved | closed
 */
export async function updateStatus(ticketId, status) {
  const { data } = await client.patch(`/api/tickets/${ticketId}/status`, { status });
  return data;
}

/**
 * Resolve a ticket with a final solution.
 * @param {string} ticketId
 * @param {string} finalSolution
 */
export async function resolveTicket(ticketId, finalSolution) {
  const { data } = await client.patch(
    `/api/tickets/${ticketId}/resolve`,
    { final_solution: finalSolution },
    { params: { user_role: "support_engineer" } }
  );
  return data;
}

/**
 * Run AI analysis (all 6 Ollama agents) on an existing ticket.
 * @param {string} ticketId
 */
export async function runAiAnalysis(ticketId) {
  const { data } = await client.post(
    `/api/tickets/${ticketId}/ai-analysis`,
    {},
    { params: { user_role: "support_engineer" }, timeout: 180000 }
  );
  return data;
}

/**
 * Get analytics summary.
 */
export async function getAnalytics() {
  const { data } = await client.get("/api/analytics/summary", {
    params: { user_role: "support_engineer" },
  });
  return data;
}

/**
 * Health check.
 */
export async function healthCheck() {
  const { data } = await client.get("/health");
  return data;
}
